---
id: 593ad788-ce8f-48b4-82da-ba3d101cecb7
---

# Introduction to Data Engineering

**Data engineering is building the systems that collect a company's data from everywhere it is created, clean it up, and deliver it to the people and programs that analyse it.**

## Before you start
<!-- bite: ef75406e-e13c-4990-9777-284dddec505d -->

You should know [[databases/03-your-first-sql-1|basic SQL]] and what a [[databases/index|database]] does. Some Python helps, because pipelines are maintained programs, but no language is required before [[data-engineering/01-what-data-engineering-is|lesson 01]]. Nothing needs installing here.

Before [[data-engineering/01-what-data-engineering-is|lesson 01]], picture a business whose records live in several places: an app here, payments there, logs elsewhere. That scattered picture makes each later lesson placeable.

By the end of this lesson you can:

- say in your own words what data engineering is for;
- say why running a business and analysing it pull towards different systems;
- name the route from storage to data quality;
- say what you will have done, and what to have ready before [[data-engineering/01-what-data-engineering-is|lesson 01]].

## What data engineering is
<!-- bite: f6f2d643-dc38-4b9b-a153-688090ceb7d5 -->

The subject exists because systems that run a business are built for doing business quickly, not for answering questions across many systems. Asking the live app database how last year's campaign customers are doing would burden real users, and the answer is spread across tools anyway. So data engineers build pipelines: automatic processes that copy data out, tidy it, and load it into a data warehouse, a database built for analysis.

Below this subject sit [[databases/index|databases]]. Above it sit its customers: [[data-analysis/index|Data Analysis]] on one side, and the modelling subjects on the other, with [[machine-learning/index|Machine Learning]] as a major consumer. The boundary is practical: get data to the right place, in a shape people can trust, and be able to say where every number came from.

Modern practice, taught in [[data-engineering/01-what-data-engineering-is|lesson 01]], loads raw data into the warehouse first and transforms it there. That habit shapes the route: storage first, then movement, then transformation, scheduling, modelling and checking.

## Think of it like this
<!-- bite: c4bc771c-694c-4106-92d3-d04912b34c01 -->

Think of the supply chain behind a busy kitchen. Ingredients arrive from many suppliers, in different packaging, at different times. Somebody checks them in, sorts what needs sorting, keeps raw deliveries raw where they should stay raw, and stores everything in a pantry the cooks can work from. The cooks are not the meal's whole story, but nothing they serve exists without that chain.

Data engineering is that chain for company records. Sources are copied out, combined and tidied into a place built for analysis, so analysts, dashboards and models cook from kept ingredients rather than supplier packaging.

The analogy stops at copying. Data can be copied and re-shaped without being consumed, and a bad delivery can be traced and redone. Pipelines must also survive partial failure, so safe rerunning, scheduling and checking the data itself are core plumbing.

## What you'll learn in this subject
<!-- bite: 33989484-de18-4095-b45e-89dc4cbf93ca -->

Read note 01 first; it lays out the whole field. Next come where data lives and how it moves, then how it is shaped and made right.

- **What Data Engineering Is** — running versus analysing, the pipeline shape, and loading raw first.
- **Warehouses, Lakes and Lakehouses** — where analytical data lives, and why column storage makes analysis fast.
- **Batch and Streaming** — scheduled chunks versus continuous processing, fresh data against complexity.
- **Ingestion and Change Data Capture** — getting data in by reading a database's own change log, deletions included.
- **Kafka and Event Streaming** — a shared, ordered log of events many systems write to and read from.
- **Distributed Processing** — splitting huge jobs across machines, and judging whether you need to at all.
- **Transformation and dbt** — transforming with SQL, with software-engineering habits around it.
- **Orchestration** — scheduling steps, handling failures, re-running past days, and safe-to-run-twice design.
- **Data Modelling for Analytics** — warehouse tables designed for fast, simple analysis.
- **Data Quality, Governance and the Stack** — correctness, provenance, and today's popular tools honestly assessed.

After the lessons come projects and interview preparation. By the end you will explain the operational split, choose storage and processing, move and transform data safely, and check the data itself.

## Check your understanding
<!-- bite: aa1e783b-42a0-4904-bbcf-86b1cb40a775 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8c97164f" -->
   Why does this subject separate the systems that run a business from the systems that analyse it?
   - [x] Live systems serve users quickly, while analysis needs combined data shaped for questions
   - [ ] Analysis is forbidden from using any data a business creates
   - [ ] A warehouse makes the live app database unnecessary
   - [ ] Pipelines exist mainly to make one query look impressive

   <details><summary>Answer</summary>

   Live systems serve users quickly and keep each tool's own records. Analysis needs data copied out, combined and tidied into a system built for questions, without burdening the live service.

   </details>

2. <!-- q: open id="da799c9b" -->
   In your own words, why is "the pipeline ran" not enough evidence that the data is right?

   <details><summary>Answer</summary>

   Model answer: a pipeline can finish while carrying stale, duplicated, incomplete or wrongly transformed data. This subject checks the data itself — correctness and provenance — rather than trusting a successful run.

   </details>

3. <!-- q: gap id="6d102b9c" answers="warehouse" -->
   Pipelines copy and tidy company data into a ___ , a database built for analysis rather than for running the app.

   <details><summary>Answer</summary>

   Warehouse. Analysts, dashboards and models work from that analytical home instead of questioning live systems directly.

   </details>

## Before moving on
<!-- bite: 15802b29-a33b-4340-859d-06705744781b -->

This subject keeps data flowing reliably from where it is created to where it can be analysed: where it lives, how it moves, how it is transformed and scheduled, and how correctness is checked. Databases sit below it; analysts and modelling subjects are its customers above.

**Done when** you can summarise in your own words what data engineering is for, name the route from storage to quality, and say what you will have done. Have ready before [[data-engineering/01-what-data-engineering-is|lesson 01]]: basic SQL, a sense of what a database does, and a picture of scattered records.

**Next:** [[data-engineering/01-what-data-engineering-is|What Data Engineering Is]] — the split between running a business and analysing it, and the shape of a pipeline.

## Related
<!-- bite: f86f9ed2-a1cb-4235-a0f6-fd1abea65c12 -->

- [[data-engineering/index|Data Engineering]] — the subject index, with reading order and key ideas.
- [[data-engineering/01-what-data-engineering-is|What Data Engineering Is]] — [[data-engineering/01-what-data-engineering-is|lesson 01]], where the operational and analytical split is taught properly.

## About this lesson
<!-- bite: a6473626-9ddb-49ae-bc48-a4fc2469ab37 -->

**Level:** Beginner. **Covers:** what this subject is about, its neighbours, and the route to quality. **Sources:** the Data Engineering index and [[data-engineering/01-what-data-engineering-is|lesson 01]].
