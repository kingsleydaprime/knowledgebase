---
id: b94a7a67-deb8-454e-ad6d-adde4f03b1f5
kind: interview-bank
---

# Data Engineering Interview Questions: The Round

These questions check whether you know *why* the pieces of a data platform exist, not just their names: why analytics leaves the production database, how changes are captured, when a cluster is worth it, and how you keep pipelines safe to rerun. The best answers reach for the simplest thing that works.

## Fundamentals

### A data pipeline, end to end
<!-- q: interview id="18b0c10e" level="intermediate" hot="2" -->

Walk me through a data pipeline.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Sources, then ingest (extract and load), then store (a warehouse or lake), then transform, then serve to dashboards, models or apps.
- An orchestrator ties the steps together, and quality checks run throughout.
- It exists because of the split between operational and analytical work: data leaves the app's database for a columnar analytical store.
- Today it's usually ELT, not ETL: load raw data first, then transform it inside the warehouse.

**Follow-up:** Why did ELT replace ETL?

**Detail worth adding:** Cloud warehouses separated storage from compute, so keeping all the raw data and transforming it in place with SQL became cheaper and simpler than running a separate transform server. And because the raw data is kept, a wrong transformation can be fixed and rerun instead of being lost forever.

**Revise:** [[data-engineering/01-what-data-engineering-is|What Data Engineering Is]].

</details>

### Analytics on the production database
<!-- q: interview id="1a33c453" level="intermediate" hot="2" -->

Why not just run analytics on the production database?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It competes with the app: a `GROUP BY` over every order uses the CPU, memory and disk that checkout needs.
- Production databases store data by row, which suits fetching one order but is the wrong shape for summing a few columns over millions of rows.
- Analytical stores keep each column together, so a query reads only the columns it needs.
- Values in one column are alike, so they compress far better.

**Follow-up:** What's the difference between a warehouse, a lake and a lakehouse?

**Detail worth adding:** A warehouse is structured, columnar and queried with SQL. A lake is cheap raw files in object storage, any format, but a bucket of files isn't a database. A lakehouse adds a transaction layer, an open table format like Iceberg or Delta, that gives those files ACID updates, deletes, schema changes and time travel. Because the format is open, the data isn't locked to one engine.

**Revise:** [[data-engineering/02-warehouses-lakes-and-lakehouses|Warehouses, Lakes and Lakehouses]].

</details>

## Moving data

### Extracting only what changed
<!-- q: interview id="76c4bab5" level="intermediate" hot="2" -->

How do you extract only what changed from a source database?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The obvious way is a watermark query, `WHERE updated_at > last_run`.
- It needs a reliable `updated_at` on every table, misses hard deletes, and has edge cases at the boundary.
- The better answer is change data capture (CDC): read the database's own change log (the WAL or binlog) instead of querying the tables.
- CDC captures deletes, runs close to real time, and puts almost no load on the source; Debezium is the usual tool.

**Follow-up:** Why does a watermark query miss deletes, and why does CDC see them?

**Detail worth adding:** A deleted row is gone, so no query can return it with a fresh `updated_at`; the warehouse keeps it forever. The change log records every write, deletes included, as an event, so CDC passes the delete along. The alternative is soft deletes (a `deleted_at` column), which pushes the problem onto every app query.

**Revise:** [[data-engineering/04-ingestion-and-change-data-capture|Ingestion and Change Data Capture]].

</details>

### Batch or streaming
<!-- q: interview id="4214876c" level="intermediate" hot="1" -->

Batch or streaming: how do you decide?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It's freshness against complexity.
- Batch works on a bounded chunk of data: simple, cheap and easy to rerun.
- Streaming never ends: always running, more complex and more expensive to operate.
- Default to batch, because most "real-time" needs are really "within a few minutes".
- Choose streaming when the data's value decays in seconds: fraud, trading, alerting.

**Follow-up:** What makes streaming genuinely hard?

**Detail worth adding:** Event time against processing time, and late data. An event that happened at 2 p.m. but arrives at 3 p.m. must still count in the 2 p.m. window. Watermarks decide how long to wait for stragglers before closing a window, trading completeness against delay.

**Revise:** [[data-engineering/03-batch-and-streaming|Batch and Streaming]].

</details>

### Why Kafka is everywhere
<!-- q: interview id="b663ff90" level="intermediate" hot="2" -->

What is Kafka, and why is it everywhere?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A distributed, durable log of events that can be replayed.
- Unlike a queue, it keeps every event, and each consumer tracks its own position in the log.
- So you can add a new consumer later and replay history from the start.
- One idea serves many jobs: messaging, streaming ingestion, carrying CDC events, and decoupling services.

**Follow-up:** Kafka guarantees ordering. Ordering of what, exactly?

**Detail worth adding:** Only within one partition. So the partition key is a real design decision: key by user and each user's events stay in order, but one very busy user overloads one partition; key randomly and the load spreads but you lose per-user ordering.

**Revise:** [[data-engineering/05-kafka-and-event-streaming|Kafka and Event Streaming]].

</details>

## Processing

### When to use Spark
<!-- q: interview id="580fa87d" level="intermediate" hot="2" -->

When would you use Spark, and when wouldn't you?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Use Spark when the data really doesn't fit on one machine (terabytes and up) or you need distributed streaming or machine learning.
- Often you wouldn't: a cloud machine can have terabytes of memory, and DuckDB, Polars and warehouses handle a surprising amount on one node.
- Most data fits on one machine, so measure before you distribute.
- A cluster by reflex buys a distributed system's complexity and the cost of shuffling data over the network for a one-machine problem.

**Follow-up:** A Spark job is slow. What's usually the cause?

**Detail worth adding:** A shuffle or skew. A shuffle moves data across the network to regroup it, which `groupBy` and `join` need. Skew is one key holding most of the rows, so one machine does most of the work while the rest wait. Fix it with a broadcast join when one side is small, a better partition key, or by "salting" the hot key into several.

**Revise:** [[data-engineering/06-distributed-processing|Distributed Processing]].

</details>

### What dbt actually does
<!-- q: interview id="21f97d2e" level="intermediate" hot="1" -->

What does dbt actually do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- You write `SELECT` statements; dbt works out the order to run them from `ref()` links between models.
- It handles how each model is stored (table, view, incremental), plus tests, documentation and lineage.
- It doesn't process data itself: it compiles SQL and tells the warehouse to run it.
- Its real contribution is software engineering for transformations: version control, review, tests and modules instead of scattered scripts.

**Follow-up:** How do you usually layer dbt models, and why?

**Detail worth adding:** Staging models clean each source one to one, intermediate models join and reshape, and marts are the final tables people query, often a dimensional model. Layering means each source is cleaned once, and a change to a source touches one staging model instead of every report.

**Revise:** [[data-engineering/07-transformation-and-dbt|Transformation and dbt]].

</details>

## Practice

### Idempotent pipelines
<!-- q: interview id="a78b185e" level="intermediate" hot="2" -->

What does idempotency mean for a pipeline, and why does it matter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Running a task twice gives the same result as running it once.
- Pipelines retry and backfill all the time, so a load that isn't idempotent double-counts on every retry.
- The pattern: each run owns one partition and replaces it completely (delete then insert, or upsert on a key) instead of appending.
- Make it a rule: every task must be safe to run twice.

**Follow-up:** Describe the kind of incident this prevents.

**Detail worth adding:** A backfill of last month reruns a task that appends, and revenue for that month triples in every dashboard. Nobody notices for a week because every job was green. With partition replacement the rerun simply rewrites the same month with the same numbers.

**Revise:** [[data-engineering/08-orchestration|Orchestration]].

</details>

### A dimensional model
<!-- q: interview id="80c53ab5" level="intermediate" hot="2" -->

Design a dimensional model for an online shop's sales.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Fact tables hold the measures you add up, one narrow row per event (one row per order line: quantity, price, discount).
- Dimension tables hold the context you group by, wide and descriptive: customer, product, date, store.
- Joined fact to dimension, this is a star schema.
- State the grain out loud: what exactly one fact row represents.

**Follow-up:** A customer moves from Lagos to Abuja. What happens to last year's "sales by city" report?

**Detail worth adding:** If you overwrite the city, last year's sales quietly move to Abuja and the report rewrites history. A slowly changing dimension of Type 2 adds a new row for the customer with valid-from and valid-to dates, so each sale joins to the city that was true at the time. This is the "did you think about history?" question.

**Revise:** [[data-engineering/09-data-modelling-for-analytics|Data Modelling for Analytics]].

</details>

### Knowing the data is correct
<!-- q: interview id="ca4780a7" level="intermediate" hot="1" -->

How do you know your data is correct?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- "The pipeline ran" isn't enough: data can be wrong while every job is green.
- Check freshness: did a source quietly stop sending?
- Check volume: did the expected number of rows arrive?
- Check the schema, and the values and their distribution (no negative prices, nulls where there shouldn't be).
- dbt tests are the first line; data-observability tools catch anomalies you didn't write a test for.

**Follow-up:** What's the sneakiest failure, and why is it monitored separately?

**Detail worth adding:** Stale but green: everything succeeds, but the numbers are quietly days old because an upstream export stopped. Pipeline monitoring only checks that jobs ran, so freshness needs its own check: "the newest row in `orders` is less than an hour old".

**Revise:** [[data-engineering/10-data-quality-governance-and-the-stack|Data Quality, Governance and the Stack]].

</details>

### Choosing the stack
<!-- q: interview id="8a199dc9" level="advanced" hot="1" -->

A team wants a Kafka, Spark, Airflow and lakehouse platform. What do you ask them?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- How big is the data, really?
- How fresh does the business need it to be?
- How many people will run the platform?
- Most of the time the answer is a warehouse (or DuckDB), dbt, one orchestrator and tests.
- The ten-tool "modern data stack" is often over-engineered for data that fits on one machine.

**Follow-up:** What is the interviewer really testing with this question?

**Detail worth adding:** Calibration: whether you match the stack to the problem or to blog posts. Naming what Kafka and Spark cost to run, and knowing the industry is consolidating back towards integrated and single-node tools, is the senior answer.

**Revise:** [[data-engineering/10-data-quality-governance-and-the-stack|Data Quality, Governance and the Stack]].

</details>

## Related
- [[data-engineering/index|The data engineering course]] · [[data-engineering/projects|Projects]]
- [[databases/interview/index|Databases interview]]: the neighbouring round
- [[INTERVIEW|Interview Prep Index]]
