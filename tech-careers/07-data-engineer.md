---
id: ed820ec0-d1fa-4e9a-9822-601ec21d5f67
---

# Data Engineer

**A data engineer builds the pipelines that collect a company's data from everywhere it lives, clean it, and deliver it to where it's used: dashboards, data scientists, and AI systems.**

## Before you start
<!-- bite: 144d9608-a085-4137-8ada-6ec531848d1e -->

You've read [[tech-careers/06-data-scientist|Data Scientist]].

After this lesson you will be able to:

- describe what a data pipeline is and what a data engineer does all day;
- explain why AI made data engineering more needed, not less;
- list the skills the job needs, in order, with the vault's subjects for each;
- describe the project that proves you can do the job;
- say how Nigerians get into data engineering.

## What a data engineer is
<!-- bite: 06ecb8d4-d272-4274-8695-59e373f173b6 -->

Somebody has to build the pipes that bring clean data to everyone else. Why are companies still hiring them while cutting other engineers? When a bank's managers open a dashboard at 8 a.m. and yesterday's numbers are already there and correct, a data engineer made that happen overnight.

## What a data pipeline is
<!-- bite: a2a4cadc-b158-420f-8998-515396a2e511 -->

![A data pipeline: data from the app database, payment events and partner files is ingested into a warehouse, transformed into tidy tables, and used by dashboards and AI models](images/tc-de-pipeline.svg)

A bank's data lives in many places: the app's database, a stream of payment events, CSV files from partners. A pipeline **ingests** (copies) it all into one **warehouse**, **transforms** it (cleans it, joins it, checks it) into tidy tables, and those tables feed dashboards and AI models.

## Think of it like this
<!-- bite: fb2a6118-ac40-42fc-a94d-7dcfbb8c7efd -->

Think of the water board. Water comes from rivers, boreholes and rain. The water board pipes it in, treats it, tests it, and delivers it to every tap, so that when you open one, clean water just comes out. Nobody thanks the water board until the water is brown.

A data engineer is the water board for data. Data scientists and AI systems are the taps.

Where the picture stops working: water is the same everywhere. Data arrives in a hundred different shapes, and the shapes keep changing when another team updates their app.

## Terms used in this lesson
<!-- bite: bd68cf89-4c30-439f-a1a1-011eb36d7cae -->

1. **Pipeline**: A pipeline is a set of automatic steps that moves data from where it starts to where it's used.
2. **Data warehouse**: A data warehouse is one big database built for analysis, holding cleaned data from across the company.
3. **Batch and streaming**: Batch moves data in big loads on a schedule (every night); streaming moves each piece as soon as it happens.
4. **dbt**: dbt is a popular tool for writing the transform step as tested SQL.
5. **Orchestration**: Orchestration is running the pipeline's steps in the right order, on schedule, and retrying or alerting when one fails.

## 1. A normal day
<!-- bite: 2b14c0a3-268b-4823-bdb0-795e98acc69f -->

![One normal day for a data engineer: stand-up, a pipeline that failed overnight, building a new pipeline, a data quality check, a meeting with the data scientists](images/tc-de-day.svg)

1. **9:00, stand-up.**
2. **9:30, fix last night's failure.** The partner changed their CSV columns; the load broke. Fix it, rerun it, add a check so it fails loudly next time.
3. **11:00, build a new pipeline**: customer complaints into the warehouse, so the AI support assistant can search them. Finish it with tests in the afternoon.
4. **15:00, quality checks**: no duplicates, no missing days, totals that match the source.
5. **16:00, meet the data scientists**: what data do they need next?

## 1. A normal day: what it tells you
<!-- bite: 6ea14e2a-0315-43e0-9e75-2f057cc17a81 -->

Good data engineering is invisible: the numbers are just there, correct, every morning. A lot of the job is making failures loud, quick to find and quick to fix.

## 2. Where it's heading: AI runs on data
<!-- bite: 31e00c91-7dee-49d3-abc1-c793457c6d5e -->

**AI made this job bigger.** Every AI feature that answers from a company's own documents or records ([[tech-careers/09-ai-engineer|lesson 09]]'s **RAG**) needs clean, current, well-organised data behind it. A model fed old or messy data gives wrong answers confidently. So companies building AI need more data engineers, even while hiring fewer people for other roles.

The World Economic Forum's *Future of Jobs Report 2025* ranks **big data specialists**, the group data engineers belong to, as the **fastest-growing** job worldwide by percentage.

## 2. Where it's heading: the official count
<!-- bite: 5bdc1e99-d2d8-4acf-8245-2ceba67eabe9 -->

![US Bureau of Labor Statistics projections for 2025 to 2035: data scientists 35%, software developers 10%, web developers and digital designers 5%, database administrators and architects 4%](images/tc-bls-growth.svg)

The US Bureau of Labor Statistics doesn't count data engineers separately. The nearest group, **database administrators and architects**, is projected to grow only **4%** from 2025 to 2035. That's mostly the *old* job, looking after one database, which the cloud now does automatically. The *new* job, pipelines and warehouses, is spread across software and data titles, so official counts undersell it.

## 3. What you need to know
<!-- bite: 2df71a1d-df97-465d-8374-7def3047aca7 -->

![The route through the vault for data engineering: Python and Git, databases and SQL, warehouses and streaming, ingestion and dbt, orchestration and quality, then feeding AI systems](images/tc-de-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 53692ebb-d193-4f86-aa07-4c9d82891205 -->

1. [[programming-fundamentals/index|Programming Fundamentals]] (in Python) and [[git/index|Git]].
2. [[databases/index|Databases]] and SQL: the language of the whole job.
3. [[data-engineering/01-what-data-engineering-is|What data engineering is]], [[data-engineering/02-warehouses-lakes-and-lakehouses|warehouses, lakes and lakehouses]], [[data-engineering/03-batch-and-streaming|batch and streaming]].
4. [[data-engineering/04-ingestion-and-change-data-capture|Ingestion]], [[data-engineering/05-kafka-and-event-streaming|Kafka]], [[data-engineering/06-distributed-processing|distributed processing]] and [[data-engineering/07-transformation-and-dbt|dbt]].
5. [[data-engineering/08-orchestration|Orchestration]], [[data-engineering/09-data-modelling-for-analytics|data modelling]] and [[data-engineering/10-data-quality-governance-and-the-stack|data quality]], with the [[devops/08-cloud/index|cloud]] it all runs on.
6. For AI work: [[ai-engineering/06-rag-and-embeddings/index|RAG and embeddings]], so you know what the AI side needs from your data.

## 4. How people get in
<!-- bite: 7e002bcd-7a70-4a47-ae20-6ad70f3121b6 -->

**Two common routes.** From **software engineering** ([[tech-careers/02-software-engineer|lesson 02]]): backend engineers who like data move across. Or from **data analysis** ([[tech-careers/06-data-scientist|lesson 06]]): analysts who get tired of waiting for clean data learn to build the pipelines themselves. Straight-in junior data engineer roles exist but are fewer.

**The proof project:** one working pipeline, running on a schedule, that:

1. pulls from at least two real sources (an API and a file, say), such as daily exchange rates and fuel prices;
2. loads into a warehouse and transforms with tested SQL (dbt);
3. runs on its own every day, and alerts you when it fails;
4. has quality checks that catch a bad load before anyone sees it;
5. feeds something visible: a dashboard, or a small AI assistant that answers from it.

## 4. How people get in: interviews
<!-- bite: 5aee6aee-93ad-4f5b-8029-0a528985983e -->

Interviews test SQL hard, then data modelling ("design the tables for a ride-hailing app"), then a pipeline design discussion. The vault's [[data-engineering/projects|Data Engineering projects]] and [[data-engineering/interview/index|Data Engineering interview prep]] cover both.

## 5. The Nigerian angle
<!-- bite: 3236054b-0dd7-4789-bbe0-8ddb3119fddf -->

**Local jobs**: banks, fintechs and telecoms have huge amounts of data and strict reporting to regulators, so they need pipelines that are correct and on time. Fintech especially ([[tech-careers/13-fintech-engineer|lesson 13]]) runs on reliable data about every payment.

**Remote jobs**: data engineering travels well remotely: the work is pipelines and code, not meetings in an office. The same signals apply as [[tech-careers/02-software-engineer|lesson 02]]: a portfolio, clear written English, working across time zones.

We haven't found a reliable, recent source for Nigerian data engineering salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: ba41ce00-aaa8-4c76-b1f7-bb5209d2dcb6 -->

1. **Tools before ideas.** There's a new data tool every month. Learn SQL, modelling and batch vs streaming first; the tools come and go.
2. **Pipelines that fail silently.** A pipeline that loads bad data quietly is worse than one that crashes. Add checks and alerts.
3. **Weak SQL.** It's the whole job. Get very good at it.
4. **Ignoring the users.** Ask the data scientists and AI team what they need before you build.

## Check your understanding
<!-- bite: 51c394ab-d293-43da-8785-ee85e17db64a -->

1. <!-- q: mcq id="f1517d82" -->
   A pipeline's steps, in order, are:

   - [ ] transform, ingest, deliver
   - [x] ingest into a warehouse, transform into tidy tables, deliver to dashboards and AI
   - [ ] deliver, transform, ingest
   - [ ] ingest, deliver, then transform inside the dashboard

   <details><summary>Answer</summary>

   Ingest (copy the data in), transform (clean, join, check), then the tidy tables feed dashboards and AI systems.

   </details>

2. <!-- q: mcq id="3ae7d1e4" -->
   A bank wants to flag a suspicious payment within seconds of it happening. Batch or streaming?

   - [ ] batch, every night
   - [x] streaming
   - [ ] batch, once a week
   - [ ] neither; use a spreadsheet

   <details><summary>Answer</summary>

   Streaming: each payment is moved and checked as soon as it happens. A nightly batch would find it hours too late.

   </details>

## Check your understanding: more questions
<!-- bite: 66f799e1-ffed-43a8-aadc-3ff779bbd4b5 -->

1. <!-- q: open id="3f3514e5" -->
   The US Bureau of Labor Statistics projects database administrators and architects to grow only 4% from 2025 to 2035, while the World Economic Forum ranks big data specialists the fastest-growing job worldwide. How can both be true?

   <details><summary>Answer</summary>

   They measure different jobs. The BLS group is mostly the old job of looking after one database, which the cloud now automates. Data engineering (pipelines and warehouses) is the new job, and it's spread across other titles in official counts.

   </details>

2. <!-- q: open id="ac66c96b" -->
   Why does a company building an AI assistant that answers from its own documents need data engineers?

   <details><summary>Answer</summary>

   The assistant answers from that data. If it's old, duplicated or messy, the assistant gives wrong answers confidently. Data engineers keep it clean, current and organised.

   </details>

3. <!-- q: open id="b30a92e9" -->
   A partner changed their CSV columns overnight and the load broke. Besides fixing it, what should the data engineer add?

   <details><summary>Answer</summary>

   A check that makes this kind of failure loud and early: validate the columns before loading, and alert when they change, so bad data never reaches the dashboards quietly.

   </details>

## Before moving on
<!-- bite: 34f44ccd-ca08-459b-baf4-29860e66e478 -->

You can describe what a pipeline does and a data engineer's day, explain why AI made the job grow, explain why official counts undersell it, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/08-machine-learning-engineer|Machine Learning Engineer]]: the people who train models on that data and put them to work.

## About this lesson
<!-- bite: b3052644-6054-4ce8-a3ff-27fddd83f820 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** World Economic Forum, [*Future of Jobs Report 2025*](https://www.weforum.org/stories/2025/01/future-of-jobs-report-2025-the-fastest-growing-and-declining-jobs/) (big data specialists the fastest-growing job by percentage). US Bureau of Labor Statistics, *Occupational Outlook Handbook*, 2025–35 edition (updated 30 November 2026): [Database Administrators and Architects](https://www.bls.gov/ooh/computer-and-information-technology/database-administrators.htm) (4%), plus the other figures in the shared chart (see [[tech-careers/06-data-scientist|lesson 06]]). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. No report we found gives a growth figure for the title "data engineer" itself, so none is quoted.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
