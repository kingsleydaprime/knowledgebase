---
id: 0b0538a3-dfc8-449a-8314-dc191d3dc5a9
kind: interview-bank
---

# Data Analysis Interview Questions: The Analyst Round

The analyst round is half live SQL and half case study. These questions check that you can write the queries analysts write every day, investigate a change with a method instead of a guess, pick metrics that lead to decisions, and tell an executive what the data says.

## The SQL screen

### Top 3 products in each category
<!-- q: interview id="edc2dd50" level="intermediate" hot="2" -->

Write a query for the top 3 products by sales in each category. Talk me through it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A window function: `ROW_NUMBER() OVER (PARTITION BY category ORDER BY sales DESC) AS rn`.
- Put that in a CTE or subquery, then filter `WHERE rn <= 3` outside it, because you can't filter on a window function in the same `WHERE`.
- `GROUP BY` can't do this: it collapses each category to one row, but you need to rank rows while keeping them.
- This question, or something close to it, is the most common analyst SQL screen.

**Follow-up:** Two products tie for third place. What changes if you use `RANK()` or `DENSE_RANK()` instead of `ROW_NUMBER()`?

**Detail worth adding:** `ROW_NUMBER()` breaks the tie arbitrarily, so you get exactly 3 rows. `RANK()` gives both tied products rank 3, so you get 4 rows (and the next rank would be 5). `DENSE_RANK()` also gives both 3 but never skips numbers, so with more ties you can get more rows. Say which one the business wants before choosing.

**Revise:** [[data-analysis/02-sql-for-analysis|SQL for Analysis]].

</details>

### Month-over-month growth
<!-- q: interview id="ca892719" level="intermediate" hot="2" -->

How would you compute month-over-month revenue growth in SQL?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- First a CTE that sums revenue per month.
- Then `LAG(revenue) OVER (ORDER BY month)` to bring last month's revenue onto each row.
- Growth is `100.0 * (revenue - prev) / prev`.
- Build it as a chain of CTEs, each one doing one step, not as nested subqueries.

**Follow-up:** What two small bugs catch people in this query?

**Detail worth adding:** Integer division: if both columns are integers, `(revenue - prev) / prev` rounds to 0, so multiply by `100.0` first. And the first month has no previous month, so `LAG` returns NULL; decide whether to show it as blank or leave it out, rather than letting a NULL or a divide-by-zero surprise someone.

**Revise:** [[data-analysis/02-sql-for-analysis|SQL for Analysis]].

</details>

### Your total doesn't match finance's
<!-- q: interview id="78ed4581" level="intermediate" hot="1" -->

Your query says revenue was £2M; finance says £2.4M. What's wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Reconcile before trusting anything: compare against a source you know is right.
- A join fan-out: a one-to-many join multiplies rows; check by comparing `COUNT(*)` with `COUNT(DISTINCT order_id)`.
- A filter that drops rows finance includes, such as a date boundary or a status.
- A definition mismatch: "completed" orders against all orders, refunds, tax, test accounts in or out.

**Follow-up:** Here your number is *lower* than finance's. Which of those causes fits best?

**Detail worth adding:** A fan-out usually makes totals *too high*, because rows are counted more than once. Too low points to a filter or a definition: an inner join that drops orders with no matching row, a timezone that moves the last day's orders out of the range, or excluding statuses finance counts. Naming fan-out as the most common analytical SQL bug, and knowing which way it pushes the number, shows real experience.

**Revise:** [[data-analysis/04-exploratory-and-diagnostic-analysis|Exploratory and Diagnostic Analysis]].

</details>

## The case study

### Revenue dropped 20%
<!-- q: interview id="1ed14f91" level="intermediate" hot="2" -->

Revenue dropped 20% last week. Walk me through how you'd investigate.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- First, is it real? Compare with normal variation and seasonality: a holiday or a five-week month can explain it.
- Break revenue down: users × conversion rate × average order value. Which factor moved?
- Segment the factor that moved by device, country and channel to find where it happened.
- Line it up with events: a release, a price change, an outage, a campaign that ended.
- Form a hypothesis and check it, saying "associated with" until you've verified the cause.

**Follow-up:** You find the drop is all on Android, starting the day of a release. Is that the cause?

**Detail worth adding:** It's a strong lead, not proof. Check that the drop appears only on the new app version and not on users still on the old one, and look for a broken step in the funnel (payment page errors, a button that doesn't respond). In practice most drops like this turn out to be seasonality or a deploy, which is why those are the first two things to check.

**Revise:** [[data-analysis/04-exploratory-and-diagnostic-analysis|Exploratory and Diagnostic Analysis]], [[data-analysis/03-metrics-and-kpis|Metrics and KPIs]].

</details>

### Shipping an A/B test winner
<!-- q: interview id="7e5619fa" level="intermediate" hot="2" -->

In an A/B test, variant B has higher conversion. Do you ship it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Not yet: is the difference statistically significant, and was the sample big enough to detect it?
- Check for a sample-ratio mismatch (a 50/50 split that came out 53/47 means something is broken in assignment).
- Check for peeking: stopping the test early because it looked good inflates false positives.
- Check for a novelty effect, where people click the new thing because it's new.
- Check the guardrail metrics: did retention or revenue get worse while conversion rose?

**Follow-up:** The result is significant with p = 0.04. What else do you report besides the p-value?

**Detail worth adding:** The effect size and its confidence interval: "conversion rose 0.3 points, somewhere between 0.01 and 0.6". A tiny but significant lift may not be worth the cost of shipping. And remember Goodhart's law: push conversion alone and you can hurt what you actually care about.

**Revise:** [[data-analysis/03-metrics-and-kpis|Metrics and KPIs]], [[data-science/06-experimentation-and-ab-testing|Experimentation and A/B Testing]].

</details>

## Metrics and product

### Measuring a feature's success
<!-- q: interview id="0f94efa6" level="intermediate" hot="2" -->

How would you measure the success of a new "save for later" feature in a shopping app?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Start from the goal and the decision it informs: keep, change or remove the feature.
- Pick an actionable metric, a rate rather than a count: the share of saved items bought within 30 days.
- Pair a leading indicator (saves per active user) with the lagging goal (purchases or revenue).
- Name a guardrail, so you don't win one metric while losing another: for example, does saving delay purchases that would have happened today?
- Define each metric precisely: who counts, over what window.

**Follow-up:** Why is "total number of saves" a poor success metric?

**Detail worth adding:** It's a vanity metric: it only goes up as the user base grows, so it can't tell you whether the feature works or what to do next. A rate per user, or a conversion from save to purchase, can go down, and a number that can go down is one you can learn from. The question is really testing whether you think in decisions or in numbers.

**Revise:** [[data-analysis/03-metrics-and-kpis|Metrics and KPIs]].

</details>

### Defining an active user
<!-- q: interview id="02772041" level="beginner" hot="1" -->

Define "active user".

<details><summary>Strong answer</summary>

**Strong answer covers:**

- There's no universal definition; it depends on the product.
- It must say how recently: daily, weekly or monthly (DAU, WAU, MAU).
- It must say doing what: any action (opening the app) or a meaningful one (placing an order, sending a message).
- It must be written down once and used by everyone.

**Follow-up:** What goes wrong when it isn't written down once?

**Detail worth adding:** Every team computes its own version, so marketing, product and finance report three different "active user" numbers to the same meeting, and the argument becomes about the number instead of the decision. A shared definition in a semantic layer or metrics store fixes it: one definition, used by every dashboard.

**Revise:** [[data-analysis/07-dashboards-and-bi|Dashboards and BI]].

</details>

### Cohort analysis
<!-- q: interview id="0c2bea64" level="intermediate" hot="1" -->

What's a cohort analysis, and why use it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Group users by when they started (the month they signed up) and track each group over time.
- It separates growth from retention: total users can rise because of new sign-ups while every cohort is leaving.
- Plotted as retention curves, one line per cohort, or as a triangle-shaped table.
- A curve that flattens (a share of users who stay for good) is the sign of product-market fit.

**Follow-up:** How does retention connect to LTV:CAC, and why does that ratio matter?

**Detail worth adding:** LTV is the value a customer brings over their lifetime, and CAC is what it costs to win them. Below 1, you lose money on each customer and growing faster loses money faster. Better retention keeps customers longer, which raises LTV and the ratio, so a cohort chart is often the fastest way to see whether the business model works.

**Revise:** [[data-analysis/05-product-and-business-analytics|Product and Business Analytics]].

</details>

## Communication and judgement

### Presenting to an executive
<!-- q: interview id="9d746600" level="intermediate" hot="2" -->

How do you present a finding to a non-technical executive?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Lead with the answer: the bottom line first.
- Then the "so what" and how big it is.
- Then the support, cut to what they need for the decision, not your process.
- One chart, one message, with the message as the chart's title.
- End with a recommendation, not a neutral pile of data.

**Follow-up:** How do you show uncertainty without losing them?

**Detail worth adding:** Give a range and say how sure you are in words: "between 5% and 9%, most likely about 7%". Never hide uncertainty with a truncated axis or false precision. This question often separates candidates most, because it shows whether they understand that the deliverable is a decision, not an analysis.

**Revise:** [[data-analysis/08-communicating-analysis|Communicating Analysis]].

</details>

### When the data disappoints a stakeholder
<!-- q: interview id="30f713a0" level="intermediate" hot="1" -->

You find the data doesn't support what your stakeholder hoped. What do you do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Present the honest finding, clearly and tactfully, with the evidence.
- Check your own work first, harder than usual, because the stakes are higher.
- Share it early and privately with the stakeholder before any big meeting, so they aren't surprised in public.
- Offer what the data *does* support, or what would test their idea properly.

**Follow-up:** Why is this worth the awkward conversation?

**Detail worth adding:** An analyst's real currency is credibility, and one confident wrong answer destroys it. If people learn your numbers bend to what they want, every future number is worthless. Integrity means presenting what the data says, not what someone wanted it to say.

**Revise:** [[data-analysis/08-communicating-analysis|Communicating Analysis]].

</details>

## Related
- [[data-analysis/index|The data analysis course]] · [[data-analysis/projects|Projects]]
- [[databases/interview/index|Databases interview]]: deeper SQL · [[ai-engineering/interview/index|AI Engineering interview]]: the statistics side
- [[INTERVIEW|Interview Prep Index]]
