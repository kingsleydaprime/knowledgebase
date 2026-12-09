---
id: 11e77f28-b03e-4521-b09b-651a66e18917
---

# Data Scientist

A data scientist turns a company's data into answers people act on. Why is it one of the fastest-growing jobs, even with AI around?

## Before you start
<!-- bite: 30e6e43e-694b-4bd8-9c16-388e8111c929 -->

You've read [[tech-careers/01-how-to-choose-a-tech-career|How to Choose a Tech Career]].

After this lesson you will be able to:

- describe a data scientist's normal day, and how the job differs from a data analyst's;
- say what the US projections show about the job, and why AI made it grow;
- list the skills the job needs, in order, with the vault's subjects for each;
- describe the project that proves you can do the job;
- say how Nigerians get into data science.

## What a data scientist is
<!-- bite: 1d2ede89-3fbe-43c7-82d6-2d457a81d058 -->

**A data scientist uses data to answer a business's questions and help it decide: should we launch this feature, why are customers leaving, which price sells best?** They pull the data, clean it, look at it, test their ideas with statistics, and then explain the answer to the people who decide.

The job sits where three things meet: **business judgement** (knowing which question matters), **statistics** (knowing whether a pattern is real or luck), and **engineering** (being able to get and handle the data yourself).

## Think of it like this
<!-- bite: 5e5df412-4984-4304-b6ab-78317326e95d -->

Think of a doctor with test results. The lab machine produces the numbers; anyone can read "blood sugar: 140". The doctor knows which tests to order, whether 140 is worrying for *this* patient, and what to tell them to do. A data scientist is the doctor for a company's numbers.

AI tools are like a faster lab machine: they produce charts and code in seconds. That makes the doctor's half (which question, is it real, what should we do) more valuable, not less.

Where the picture stops working: a doctor's patient is one person. A data scientist's "patient" is a whole business, and the advice can move millions of naira.

## Terms used in this lesson
<!-- bite: 022ef830-7f72-41c4-bdc0-0de4796580f8 -->

1. **Data analyst**: A data analyst reports what happened (sales fell 8% last month) with SQL, spreadsheets and dashboards; a data scientist goes further into why, what will happen, and what to do.
2. **A/B test**: An A/B test shows two versions of something to two random groups of users and measures which does better.
3. **Statistically significant**: A result is statistically significant when it's unlikely to be just luck.
4. **Notebook**: A notebook (like Jupyter) is a file that mixes code, charts and notes, where most data science work happens.
5. **Stakeholder**: A stakeholder is anyone with a say in the decision: a product manager, a head of marketing, a CEO.

## 1. A normal day
<!-- bite: 59a26e5e-1a16-44ae-b1d7-daa7d2de4284 -->

![One normal day for a data scientist: stand-up, a question from the product team, cleaning and exploring data, checking an A/B test, presenting a finding](images/tc-ds-day.svg)

1. **9:00, stand-up.**
2. **9:30, pin down the question.** "Is the new sign-up page better?" At what: sign-ups, or users still active a month later?
3. **10:30, get the data**, with SQL and Python (an AI assistant drafts the queries), clean it, and look at it.
4. **13:00, check the A/B test**: is the difference real, or luck? Is anything broken in how users were split?
5. **15:00, present it**: one chart, one clear answer, what it means, how sure we are.

## 1. A normal day: what it tells you
<!-- bite: d9b6d883-d7a3-459f-bfff-d191689f7c2e -->

The code is the middle of the job, and AI writes more of it every year. The two ends are the person's: **asking the right question** at the start, and **explaining the answer so someone acts on it** at the end.

## 2. Where it's heading: fast growth
<!-- bite: 63b47979-1724-4508-9189-1754e2040c99 -->

![US Bureau of Labor Statistics projections for 2025 to 2035: data scientists 35%, software developers 10%, web developers and digital designers 5%, database administrators and architects 4%](images/tc-bls-growth.svg)

The US Bureau of Labor Statistics projects data scientist jobs to grow **35%** from 2025 to 2035, more than three times as fast as software developers (10%). It counts about **275,600** data scientists in 2025, with a typical entry point of a **bachelor's degree**.

The World Economic Forum's *Future of Jobs Report 2025* also ranks **big data specialists** first among the fastest-growing jobs worldwide, with AI and machine learning specialists close behind.

## 2. Where it's heading: why AI helped
<!-- bite: 2b6d9890-d7cb-4e92-8d65-808f32a582f2 -->

**Why AI made the job grow.** Every AI feature needs someone to ask "is it actually working?": does the new chatbot cut complaints, or just annoy people? That's a data science question. And companies collecting more data means more questions to answer.

**What changed inside the job.** Writing pandas code and plotting charts got much faster with AI assistants. So employers care less about whether you can *write* the analysis and more about whether you can *trust* it: spot a broken experiment, a misleading average, a chart that hides the real story.

## 3. What you need to know
<!-- bite: 734f4a38-6cbb-42ff-9dc2-40301a016ce6 -->

![The route through the vault for data science: Python and Git, data analysis with SQL, statistics, the data science subject, classical machine learning, then communicating findings](images/tc-ds-route.svg)

Learn them in the order the picture shows; the next part lists each one with its subject.

## 3. What you need to know, in order
<!-- bite: c3d4ea20-4340-4e25-b12f-994d16cb614f -->

1. [[programming-fundamentals/index|Programming Fundamentals]] (in Python) and [[git/index|Git]].
2. [[data-analysis/index|Data Analysis]]: [[data-analysis/02-sql-for-analysis|SQL]], metrics, dashboards. This is also the usual first job.
3. Statistics: [[mathematics/05-probability-statistics/index|Probability and Statistics]], then [[data-science/02-descriptive-statistics|descriptive]] and [[data-science/03-inferential-statistics|inferential statistics]].
4. [[data-science/index|Data Science]]: exploring data, visualising it, [[data-science/06-experimentation-and-ab-testing|A/B tests]] and [[data-science/07-causal-inference-and-econometrics|causal inference]].
5. [[machine-learning/index|Machine Learning]] up to [[machine-learning/05-model-evaluation/index|model evaluation]] and [[machine-learning/06-classical-ml/index|classical ML]].
6. [[data-analysis/08-communicating-analysis|Communicating analysis]]: the step that turns work into decisions.

## 4. How people get in
<!-- bite: 4a2f6a8e-52d4-4af4-a443-fb09a20955da -->

**Usually through data analysis.** Most data scientists start as data analysts (SQL, dashboards, reports), then add statistics and machine learning on the job. Some come straight in with a degree in statistics, economics, maths or computer science; a master's helps for research-heavy roles but isn't required for most.

**The proof project:** one analysis that answers a real question, published with its data and code. It should:

1. start from a question someone would actually pay to answer;
2. use a real, messy dataset, cleaned by you, with the cleaning steps shown;
3. test whether the pattern is real, not just show a chart;
4. say how sure you are, and what could make you wrong;
5. end with a one-page summary a manager could read in two minutes.

## 4. How people get in: what to show
<!-- bite: 39b4c196-4fe2-458d-922a-a8918a4c0742 -->

A good question with Nigerian data stands out: food prices from the National Bureau of Statistics, or Lagos traffic, or fuel queues. It shows you can find data, not just download a tidy practice set.

The vault's [[data-science/projects|Data Science projects]] and [[data-analysis/interview/index|Data Analysis interview prep]] give you practice and the questions interviews ask: SQL, statistics and "how would you test this?".

## 5. The Nigerian angle
<!-- bite: 462cf525-cb37-474d-8fab-9de1d26c2f57 -->

**Local jobs**: banks, fintechs, telecoms and e-commerce hire data analysts and data scientists to understand customers, catch fraud and set prices. Most start as analysts.

**Government training:** **3MTT** (lesson 02) trains people in data analysis and data science among its skills. It's a structured start; the portfolio still gets you hired.

**Remote jobs** abroad are harder to get than in software, because data science depends on knowing the business and often on access to private data. Many Nigerians get a few years of local experience first, then move to remote roles.

We haven't found a reliable, recent source for Nigerian data science salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: bfa48315-71e0-4577-a4dd-0c70eae947ff -->

1. **Model first, question second.** A fancy model answering the wrong question is worth nothing. Start with the question.
2. **Skipping statistics.** AI can write the code; it can't tell you whether your test was fair. That's your job.
3. **Charts with no conclusion.** Every analysis should end in "so we should…".
4. **Only tidy practice datasets.** Real data is messy. Show you can handle that.

## Check your understanding
<!-- bite: 92fed325-82c8-459b-9a6e-ec77f78c6800 -->

1. <!-- q: mcq id="da486645" -->
   A bank asks: "Sales of our new savings product fell 8% last month. Why, and what should we change?" Which part is the data analyst's report, and which the data scientist's?

   - [ ] both parts are the analyst's
   - [x] "fell 8%" is the analyst's report; "why, and what to change" is the data scientist's
   - [ ] both parts are the data scientist's
   - [ ] "fell 8%" is the data scientist's; "why" is the analyst's

   <details><summary>Answer</summary>

   The analyst reports what happened (fell 8%). The data scientist goes into why it happened and what to do about it.

   </details>

2. <!-- q: exact id="08ce4295" answer="35" accept="35%" -->
   The US Bureau of Labor Statistics projects growth for 2025 to 2035: data scientists 35%, software developers 10%, web developers and digital designers 5%. By what percentage will data scientist jobs grow? (Type the number.)

   <details><summary>Answer</summary>

   35%, more than three times the software developer figure.

   </details>

## Check your understanding: more questions
<!-- bite: d7e3c766-1982-40a1-b1aa-a000489ec2e2 -->

1. <!-- q: open id="8b332fcf" -->
   AI assistants now write most of the pandas code and charts. Give one reason this made data scientists more needed, not less.

   <details><summary>Answer</summary>

   Any one: every AI feature needs someone to measure whether it really works; faster analysis means more questions get asked; someone still has to judge whether a result is real and explain it so people act.

   </details>

2. <!-- q: open id="047979ae" -->
   A product team ran an A/B test: page A got 1,000 sign-ups from 20,000 visitors, page B got 1,030 from 20,000. They want to switch to B. What should a data scientist check before agreeing?

   <details><summary>Answer</summary>

   Whether the difference (5.0% against 5.15%) is statistically significant or just luck, whether users were split randomly and fairly, and whether more sign-ups also means more people who stay.

   </details>

3. <!-- q: open id="24ab1dbd" -->
   List three things the proof project should show.

   <details><summary>Answer</summary>

   Any three: a question someone would pay to answer; real, messy data cleaned by you; a test of whether the pattern is real; how sure you are; a one-page summary for a manager.

   </details>

## Before moving on
<!-- bite: f1ac1703-0060-4eb4-a201-c424154aca07 -->

You can describe a data scientist's day, tell it apart from a data analyst's, explain why the job is growing, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/07-data-engineer|Data Engineer]]: the people who get clean data to the data scientist in the first place.

## About this lesson
<!-- bite: 91c40b1b-bb9b-4984-8d33-0c619ebbd4bd -->

- **Level:** beginner. Lesson 06 of [[tech-careers/index|Tech Careers]].
- **Sources:** US Bureau of Labor Statistics, *Occupational Outlook Handbook*, 2025–35 edition (pages updated 30 November 2026): [Data Scientists](https://www.bls.gov/ooh/math/data-scientists.htm) (35% growth, 275,600 jobs in 2025, bachelor's degree typical), [Software Developers](https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm) (10%), [Web Developers and Digital Designers](https://www.bls.gov/ooh/computer-and-information-technology/web-developers.htm) (5%), [Database Administrators and Architects](https://www.bls.gov/ooh/computer-and-information-technology/database-administrators.htm) (4%). World Economic Forum, [*Future of Jobs Report 2025*](https://www.weforum.org/stories/2025/01/future-of-jobs-report-2025-the-fastest-growing-and-declining-jobs/) (big data specialists first among the fastest-growing jobs). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
