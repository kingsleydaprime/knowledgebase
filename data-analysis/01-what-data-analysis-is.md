---
id: bcfde595-6223-46ab-996d-b61a5b71cc35
---

# What Data Analysis Is

**Data analysis is the work of answering questions with data so that someone can make a better decision.**

## What data analysis is
<!-- bite: 124f719f-02e4-463b-ade4-ce7204664c95 -->

What does that look like day to day? When a shop owner checks which items sold best last month before ordering new stock, that is data analysis. Every company with an app, from a bank to a food delivery service, has people doing this job.

## Think of it like this
<!-- bite: 4e731dd5-a726-454c-b631-a4c1b5b7e322 -->

A company collects mountains of data — every order, click, signup, support ticket. On its own it's just numbers. **Data analysis is the work of answering questions with that data so someone can make a better decision:** *"Why did sales drop last month?" "Which customers are about to churn?" "Is the new feature working?"*

The analyst's job isn't to build the warehouse (that's engineering) or to train a predictive model (that's science) — it's to **turn data into a decision**, usually with SQL and a chart, fast enough to matter.

## The three data roles, distinguished
<!-- bite: 4fce49e0-3e90-4ff1-b894-3f0a43ff20c8 -->

This is the most common confusion, so it's worth being precise. The three data disciplines form a stack, each with a different deliverable:

| | Deliverable | Primary tools | The question |
|---|---|---|---|
| **Data engineer** | A reliable pipeline / warehouse | SQL, Python, Spark, dbt, Kafka | "How do we get the data here, clean and fresh?" |
| **Data analyst** | **A decision or a recommendation** | **SQL, BI tools, spreadsheets, stats** | "What does the data say we should do?" |
| **Data scientist** | A model or a rigorous statistical answer | Python/R, stats, ML | "Can we predict / prove this?" |

- **[[data-engineering/index|Data engineering]]** builds the warehouse the analyst queries → the plumbing
- **Data analysis** (this track) turns that data into answers → **the last mile, and the most common data job**
- **[[data-science/index|Data science]]** brings statistical rigour and predictive modelling → the deep end

**The lines blur** — a "data analyst" at a small company does all three; "analytics engineer" is a hybrid of analyst and engineer who models data in [[data-engineering/07-transformation-and-dbt|dbt]]; and the analyst reaches into the [[data-science/index|data-scientist toolkit]] for [[data-science/06-experimentation-and-ab-testing|A/B tests]] and [[data-science/03-inferential-statistics|hypothesis testing]]. But the *deliverable* distinguishes them: **the analyst's output is a decision, communicated to someone who acts on it.**

## The analytics maturity spectrum
<!-- bite: c07fe905-25ae-4dd7-92b9-18dd9cac149d -->

Analysis comes in four levels of ambition, and knowing which one a question needs keeps you from over- or under-engineering the answer:

```text
   DESCRIPTIVE   "what happened?"           ← reports, dashboards. Most analysis
       ↓
   DIAGNOSTIC    "why did it happen?"        ← drill-down, root-cause. The hard, valuable part
       ↓
   PREDICTIVE    "what will happen?"         ← forecasting, models → data science
       ↓
   PRESCRIPTIVE  "what should we do?"        ← optimisation, recommendation
```

**Most day-to-day analysis is descriptive and diagnostic** — what happened and why — and *diagnostic is where analysts earn their keep*, because "sales dropped" is easy and "sales dropped *because* the checkout broke for mobile users in Germany" is the insight someone can act on → [[data-analysis/04-exploratory-and-diagnostic-analysis|diagnostic analysis]]. Predictive and prescriptive shade into [[machine-learning/index|data science]].

## The analysis workflow
<!-- bite: 4df5476a-dee5-4d91-a519-00903a3132fc -->

Every good analysis follows the same arc, and the beginner mistake is starting in the middle (at the data) instead of the start (the question):

```text
1. QUESTION    what decision does this inform? Be specific
2. DATA        find it, get it, understand it, TRUST it
3. ANALYSE     explore, slice, compute, test
4. COMMUNICATE the finding — as a decision, not a data dump
5. DECISION    someone acts. THIS is the point
```

**Steps 1 and 4 are where analyses fail, and they're the non-technical ones.** A technically perfect analysis of the wrong question is useless; a correct finding communicated as a wall of numbers gets ignored. **The analyst's real skill is bracketing the technical middle with a sharp question and a clear "so what"** → [[data-analysis/08-communicating-analysis|communicating]].

## The one idea that defines the job
<!-- bite: 1ab821f1-a04c-448e-b8d5-6193b5d35ce8 -->

> **The deliverable is a decision, not a number.**

An analysis that produces a correct number nobody acts on has failed. This reframes everything:

- **Start from the decision**, not the data — "what would we do differently depending on the answer?" If nothing, don't do the analysis
- **Precision matters only up to the decision** — you don't need the churn rate to four decimal places if the action is the same at 8% and 8.4%
- **Communication is half the job**, not an afterthought — the [[data-science/01-the-data-scientist-role|same lesson the data-scientist track opens with]]
- **Actionable beats interesting** — a small finding that changes a decision beats a fascinating one that changes nothing

This is why the best analysts are as much *business* people as technical ones: they understand what the organisation is trying to do, so they ask the questions worth answering.

## What this track covers
<!-- bite: 87706b1e-e80b-4175-8bbf-2e21de7bfb6c -->

The analyst's actual toolkit, and where each fits:

- **[[data-analysis/02-sql-for-analysis|SQL for analysis]]** — the primary tool. Window functions, CTEs, the analytical query patterns
- **[[data-analysis/03-metrics-and-kpis|Metrics and KPIs]]** — defining what's worth measuring
- **[[data-analysis/04-exploratory-and-diagnostic-analysis|Exploratory and diagnostic analysis]]** — the "why did it change" skill
- **[[data-analysis/05-product-and-business-analytics|Product and business analytics]]** — funnels, cohorts, retention, LTV
- **[[data-analysis/06-time-series-analysis|Time series]]** — trends, seasonality, forecasting
- **[[data-analysis/07-dashboards-and-bi|Dashboards and BI]]** — self-serve, the semantic layer, dashboard design
- **[[data-analysis/08-communicating-analysis|Communicating analysis]]** — turning findings into decisions

It **borrows** the statistical rigour (hypothesis testing, A/B tests, causal inference) from the [[data-science/index|data-scientist track]] rather than duplicating it, and consumes the warehouse the [[data-engineering/index|data-engineering track]] builds.

## Key insight
<!-- bite: 45a90cab-e81a-4ce9-b420-b0d3cab14b0c -->

**Data analysis is the discipline of turning data into a decision — distinct from engineering (which builds the pipeline) and science (which builds models) by its deliverable, which is an answer someone acts on.** Most of the work is descriptive and diagnostic ("what happened, and why"), the primary tool is SQL, and the two places analyses actually fail are the non-technical bookends: asking a question tied to a real decision, and communicating the finding as a "so what" rather than a number. Internalise "the deliverable is a decision, not a number" and the rest of the craft organises itself around it.

## Related
<!-- bite: e6232441-e8a0-4ad4-8f94-576ac47ea22c -->
- [[data-analysis/02-sql-for-analysis|SQL for analysis]] — the analyst's primary tool
- [[data-engineering/index|data engineering]] — the layer that feeds this · [[data-science/index|data science]] — the rigorous end
- [[data-analysis/03-metrics-and-kpis|metrics and KPIs]] — defining what to measure
- [[data-science/01-the-data-scientist-role|the data scientist role]] — the neighbouring discipline

## About this lesson
<!-- bite: 4c0b7377-6e09-44f4-8c11-cc350fbf4bc5 -->

**Level:** Beginner. **Covers:** the analyst discipline, how it differs from data science and data engineering, and the one thing that defines the job.

*Source: [reference] — Sep 2026.*
