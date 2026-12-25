---
id: f5a2ee22-34f5-4434-ad69-bb668b5f0977
---

# Introduction to Data Analysis

**Data analysis is using stored data to answer a business question, so that someone can make a better decision.**

## Before you start
<!-- bite: 0607a9fe-02ea-4964-9fee-6eaf2ca447d1 -->

You should be able to write basic SQL before the main skill lessons. [[databases/03-your-first-sql-1|Your First SQL Queries]] teaches it, and this subject spends its effort on analysis rather than repeating basics. Nothing needs installing here.

Before [[data-analysis/01-what-data-analysis-is|lesson 01]], have one business question in mind if you can: why a number changed, where people drop out, whether a change helped. You need neither its data nor answer here.

By the end of this lesson you can:

- say in your own words what data analysis is for;
- say how an analyst differs from a data engineer and a data scientist;
- name the route from framing to communicating;
- say what you will have done, and what to have ready before [[data-analysis/01-what-data-analysis-is|lesson 01]].

## What data analysis is
<!-- bite: 5e028d8e-d034-45f7-b735-1fc06eb40767 -->

The subject exists because companies collect more records than anyone can read, yet decisions still have to be made from them. A correct number nobody acts on has not done its job. The analyst's deliverable is a decision or recommendation, supported by data pulled, checked and explained clearly enough to use.

SQL is the main tool, because data usually lives in databases. Spreadsheets and dashboards help explore and present, and clear writing matters as much as the query. This is the most common data job, and most of the route is daily descriptive and diagnostic work: what happened, and why.

Its neighbours hold the two ends. [[data-engineering/index|Data engineers]] build the systems that collect and store the data. [[data-science/index|Data scientists]] build statistical models and run careful experiments. Analysts turn stored data into decisions, borrowing rigour from the science side when a question needs it.

## Think of it like this
<!-- bite: 70f23a4d-a2b9-4cfa-a9c3-9eb4f068561f -->

Think of a coach reviewing a match recording between games. The recording already exists; the coach's job is not to build the stadium. It is to watch with a question in mind, find where the pattern changed, and turn that into one clear instruction the team can act on.

Analysis is close. The records already exist somewhere. The analyst frames the question, checks whether the records can be trusted, breaks the number down until the change has a cause, and presents a decision rather than a pile of figures.

The analogy stops at the scoreboard. A match has one obvious result; business numbers move for seasonal, weekly and accidental reasons that look exactly like a real change. The coach also sees the players directly, while the analyst sees only what was recorded, which may be incomplete or defined in a disputed way. Much of the route is separating a real change from normal ups and downs.

## What you'll learn in this subject
<!-- bite: 5ac7c9b6-3d97-43b6-b006-35c1626bab7c -->

Read in order. The first lesson sets the frame, the second is the main skill, and the middle lessons are the daily job of measuring, diagnosing change, and following people through a process.

- **What Data Analysis Is** — analysts beside engineers and scientists, the steps of an analysis, and why the result is a decision.
- **SQL for Analysis** — calculations across related rows, named sub-queries, common patterns and traps.
- **Metrics and KPIs** — choosing what to measure, and why a number decays once people are judged on it.
- **Exploratory and Diagnostic Analysis** — trusting a dataset, and a stepwise method for why a number changed.
- **Product and Business Analytics** — drop-out, return, and whether a customer earns more than they cost to win.
- **Time Series Analysis** — trend, seasonal pattern and noise, and simple forecasts.
- **Dashboards and BI** — one agreed definition per number, and why most dashboards go unused.
- **Communicating Analysis** — leading with the answer and turning findings into action.

After the lessons come practice exercises with solutions, projects, and interview preparation. By the end you will turn a vague request into a decision-tied question, investigate a changed number, analyse movement and return over time, and present findings people act on.

## Check your understanding
<!-- bite: adfd9321-c3c8-4348-ba67-760c5f6cfbf2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="54a800a3" -->
   An analyst produces an accurate figure, shows it to the team, and nothing changes as a result. How should that piece of work be judged?
   - [x] It has not finished its job, because the deliverable is a decision
   - [ ] It is complete, because accuracy is the whole point of analysis
   - [ ] It belongs to data engineering, because a database produced the figure
   - [ ] It belongs to data science, because a number was calculated

   <details><summary>Answer</summary>

   It has not finished its job. Analysis starts from a question tied to a decision and ends when somebody can act differently. A correct number nobody acts on has not done its work.

   </details>

2. <!-- q: open id="6a987f8d" -->
   In your own words, what separates a data analyst from a data engineer and a data scientist?

   <details><summary>Answer</summary>

   Model answer: engineers build the systems that collect and store trustworthy data, scientists build statistical models and run careful experiments, and analysts use stored data to answer business questions that lead to decisions. The deliverable distinguishes them.

   </details>

3. <!-- q: gap id="3409a6b9" answers="decision" -->
   In this subject, the result of an analysis is a ___, not merely a number.

   <details><summary>Answer</summary>

   Decision. The number is evidence; the analysis succeeds when it changes what somebody does.

   </details>

## Before moving on
<!-- bite: 7267b610-ca9e-4e5d-8340-f9293cc07414 -->

This subject turns stored data into decisions: frame a question worth answering, trust the data, find why numbers changed, and communicate so people act. Delivering the data and deepening the statistics are neighbouring subjects.

**Done when** you can summarise in your own words what data analysis is for, name the route from framing to communicating, and say what you will have done. Have ready before [[data-analysis/01-what-data-analysis-is|lesson 01]]: basic SQL, and one real business question.

**Next:** [[data-analysis/01-what-data-analysis-is|What Data Analysis Is]] — how analysts differ from engineers and scientists, and why the result is a decision, not a number.

## Related
<!-- bite: 694a674b-5674-4dbe-a015-95036c5510c5 -->

- [[data-analysis/index|Data Analysis]] — the subject index, with reading order, practice and key ideas.
- [[data-analysis/01-what-data-analysis-is|What Data Analysis Is]] — [[data-analysis/01-what-data-analysis-is|lesson 01]], where the analyst's role and workflow are taught properly.

## About this lesson
<!-- bite: 9f8ed7ec-8084-4358-b335-ed51e4a4354e -->

**Level:** Beginner. **Covers:** what this subject is about, its neighbours, and the route to dashboards and communication. **Sources:** the Data Analysis index and [[data-analysis/01-what-data-analysis-is|lesson 01]].
