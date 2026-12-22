---
id: be1b51f6-844f-43a4-a847-c473c52aa16b
---

# SLOs and Chaos 1: How Reliable Is Reliable Enough

**An SLI (service level indicator) is a measurement of what customers experience: the share of orders placed successfully and quickly, say.**

## Before you start
<!-- bite: e2c65af9-fab5-484b-a5da-4557c5f2be18 -->

You should have metrics and RED from [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]], and the load numbers from [[backend/frameworks/flask/08-production/079-load-testing-1|Load Testing 1]].

After this lesson you will be able to:

1. Choose SLIs customers would notice, and set SLO targets with an error budget.
2. Measure the SLIs from the histograms (buckets at the thresholds), recording rules included.
3. Alert on burn rate, how fast the budget is being spent, with short+long windows and minimum counts.

## What SLIs, SLOs and error budgets are
<!-- bite: 7200ef2b-ccc4-461f-9a7f-8c40940b7ab6 -->

"99.9% uptime" sounds impressive and means almost nothing. So how reliable does Mama Put actually need to be, how fast may it spend that reliability, and how do you know before customers do? **An SLO (service level objective) is the target for that measurement: 99.5% over 30 days. The gap between 100% and the SLO is the error budget: how much failure you can afford this month while still meeting the promise.** The budget is the point. While you have it, you may deploy risky things; when it's spent, you stop and fix reliability first. It turns "is it reliable enough?" from an argument into arithmetic.

This is part 1 of 2. Here: SLIs, targets, budgets, measurement and burn-rate alerts. Part 2 breaks things on purpose with a fault proxy and checks the defences actually defend.

## Where we stopped
<!-- bite: cc55e888-59b2-4a84-ab69-c1d16c1f2de5 -->

Observability 3 left us with rough alert thresholds ("error rate over 2%", "p95 over 1 s"), numbers nobody derived, firing on causes, tuned by nobody. They page too late for slow leaks (a 1% failure rate all month never trips 2%, yet spends the whole budget) and too eagerly for blips. What reliability *means* for Mama Put's customers hasn't been written down anywhere.

## Think of it like this
<!-- bite: da0b2ed7-d58e-421b-b324-71c29c81d884 -->

Mama promises the market association: "My jollof will be ready within 15 minutes, 99 times in 100." Not always, rain, a gas failure, life. But she counts. Of 1,000 lunches, 10 may be late. That's her budget for lateness this month.

While she has budget left, she can try the new pot, let the new helper cook alone, experiment. When the budget's gone, she stops experimenting and cooks the safe way until it refills. The promise, the count, and the spending rule were all agreed *before* the bad Friday.

**Where the picture stops working.** Mama counts lates herself. Our counts come from histograms and recording rules, which means the measurement design (buckets, windows, minimum counts) becomes part of the promise, and a badly designed measurement can page at 3 a.m. for one customer's bad night.

## Terms used in this lesson
<!-- bite: f72f76b7-4afa-48f4-b9a2-5396da723a09 -->

1. **SLI**: This is a measured ratio of good events to total events, as close to the customer as possible: orders not 5xx and under 800 ms, divided by all order attempts.
2. **SLO**: This is the target for an SLI over a window: 99.5% of order attempts good, over 30 days.
3. **Error budget**: This is (1 − SLO) × expected volume: how many bad events the month allows. 0.5% × 60,000 orders = 300.
4. **Burn rate**: This is the current error ratio divided by the allowed ratio. Burn 10 at 99.5% SLO means errors arriving ten times faster than the budget allows.
5. **Recording rule**: This is a Prometheus rule that pre-computes an SLI series, so alerts and dashboards read finished ratios, not raw math repeated per query.

## Step 1: choosing SLIs
<!-- bite: f7b19731-0608-4da7-b54d-4a6f9b797434 -->

An SLI should be something a customer would notice and care about, measured as close to them as you can. Three for Mama Put, in this subject's route shapes (menu versioned, orders mounted once):

1. **Placing an order.** Of all `POST /orders` and `POST /orders/{id}/payments` requests, the share that **didn't fail on our side** (not 5xx) **and** answered within **800 ms**. A `422 kitchen-full` or `422 sold-out` counts as good: the system did its job and told the truth. A shed `503` from Load Testing 2 counts as bad: the customer couldn't order.
2. **Seeing the menu.** Of all `GET /v2/menu` and `GET /v2/menu/{id}`, the share not 5xx and within **300 ms**. (The legacy and `/v1` mounts are counted separately under Versioning 2's sunset question, not in this SLI.)
3. **Payments settling.** Of all payments Paystack says succeeded, the share we marked paid within **2 minutes**, from the webhook or from our own verify call (Payments and Webhooks 2). A payment we never notice means food cooked late, or not at all, for money already taken.

Not on the list: CPU, memory, thread occupancy, the outbox backlog, Redis. Those are **causes**. They stay on dashboards and as tickets (Observability 3's table), but they don't define reliability. A busy CPU with happy customers is a good day.

## Step 2: the targets and the budget
<!-- bite: 36a46692-c14a-4b74-a35f-19bfdb2f8b0d -->

| SLI | SLO over 30 days | Roughly allows |
|---|---|---|
| Placing an order | 99.5% | 300 bad of 60,000 attempts |
| Seeing the menu | 99.9% | 1 in 1,000 slow or failed |
| Payments settling | 99.9% within 2 minutes | 1 in 1,000 late |

Why 99.5% for orders and not 99.99%? Each extra nine costs a great deal (more copies, more on-call, slower releases), and customers on Lagos mobile networks already see their own connection fail more often than one in 200. A target above what customers can notice buys nothing. Payments get a stricter target because a late one means money taken and no food.

The budget is what makes the SLO useful. **While there's budget left**, the team can deploy on a Friday, run part 2's chaos experiments, and try the risky migration. **When it's spent**, the agreed policy kicks in: no new features until the SLI recovers, and the next week goes on whatever spent it. Write that policy down in `ops/SLO.md`, and agree it with Mama before you need it, not during an outage.

## Seeing the budget
<!-- bite: 6c44a6c0-d219-4bdd-83a3-8908a554b605 -->

30 days, about 60,000 orders, and what spending looks like.

![Thirty days at about sixty thousand order attempts with a ninety nine point five percent objective allow three hundred bad orders: a five percent failure rate burns at rate ten and spends the month in seventy two hours, while the three burn alerts fire at fourteen point four for one hour spending two percent of the budget, at six for six hours spending five percent, and at one for three days spending ten percent, each also requiring a minimum attempt count.](../../../images/fl11a-error-budget.svg)

## Step 3: measuring the SLIs, buckets at the thresholds
<!-- bite: 17b0dc40-b5ad-4473-81fd-729d8adcc199 -->

The order SLI needs "answered within 800 ms" counted from Observability 2's histogram. A histogram can only count "at or under" one of its **bucket boundaries**, and our buckets were `[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5]`: no 0.3, no 0.8. So the first change is to the hand-rolled histogram's bucket list, one line in the registry setup:

```python
metrics.h = metrics.histogram(
    "http_request_duration_seconds", "How long HTTP requests take",
    ["method", "route", "status"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.3, 0.5, 0.8, 1, 2.5, 5],  # 0.3 and 0.8 are SLO edges
)
```

Then recording rules in `ops/rules/slo.yml` turn raw counts into one SLI series per window. The route regexes use this subject's patterns verbatim (Werkzeug templates, orders unversioned):

```yaml
groups:
  - name: slo-orders
    rules:
      - record: sli:orders:total:rate5m
        expr: sum(rate(http_request_duration_seconds_count{method="POST", route=~"/orders|/orders/<int:order_id>/payments"}[5m]))
      - record: sli:orders:good:rate5m
        expr: sum(rate(http_request_duration_seconds_bucket{method="POST", route=~"/orders|/orders/<int:order_id>/payments", status!~"5..", le="0.8"}[5m]))
      - record: sli:orders:error_ratio:rate5m
        expr: 1 - sli:orders:good:rate5m / sli:orders:total:rate5m
      # the same three for 30m, 1h, 6h and 3d windows
```

The payments SLI comes from a new histogram observed inside `settle`: `payment_settle_delay_seconds`, the time from Paystack's `paid_at` to the moment we marked the payment paid, with a bucket at 120. And a small job in the worker counts, every minute, Paystack payments older than 2 minutes that we still haven't marked paid, because a payment we never heard about never reaches `settle` at all. Payments and Webhooks 5's reconciliation catches those the next morning; this counts them in minutes.

Add the rule file to `ops/prometheus.yml` under `rule_files`, and Prometheus works the rules out every 30 seconds.

## Step 4: burn rates
<!-- bite: aeeca36a-d7ef-475d-82e5-92096c41898b -->

The burn rate turns "how many errors" into "how fast are we spending the month":

```text
burn rate = error ratio in the window ÷ (1 − SLO)
```

With the order SLO at 99.5%, the allowed error ratio is 0.005. If 5% of orders are failing right now, the burn rate is 0.05 ÷ 0.005 = **10**: ten times faster than the budget allows, so at that pace the month's 300 orders are gone in 720 ÷ 10 = 72 hours.

How much of the month does a burn rate spend in a given time?

```text
share of the month's budget spent = burn rate × hours in the window ÷ 720
```

That gives the three standard alerts, from Google's SRE workbook:

1. **Burn rate 14.4 over 1 hour**: 14.4 × 1 ÷ 720 = **2%** of the month gone in one hour. At that rate the month lasts 720 ÷ 14.4 = 50 hours. Page someone now.
2. **Burn rate 6 over 6 hours**: 6 × 6 ÷ 720 = **5%** gone. Page.
3. **Burn rate 1 over 3 days**: 1 × 72 ÷ 720 = **10%** gone, slowly. That's a ticket for working hours, not a phone call at night.

## Step 5: the alert rules, with the minimum-count guard
<!-- bite: 82425ad8-c9ce-4e9f-a8bb-d9f067cab494 -->

Each alert checks a **long window** (is real damage done?) and a **short window** (is it still happening?), so an alert stops firing soon after the problem stops, instead of an hour later:

```yaml
groups:
  - name: slo-alerts
    rules:
      - alert: OrdersBudgetBurningFast
        expr: |
          sli:orders:error_ratio:rate1h > (14.4 * 0.005)
          and sli:orders:error_ratio:rate5m > (14.4 * 0.005)
          and sli:orders:total:rate1h * 3600 > 50
        labels: { severity: page }
        annotations:
          summary: "Orders failing at {{ $value | humanizePercentage }}: 2% of the month's budget per hour."
          runbook: "ops/runbooks/orders.md"
      - alert: OrdersBudgetBurning
        expr: |
          sli:orders:error_ratio:rate6h > (6 * 0.005)
          and sli:orders:error_ratio:rate30m > (6 * 0.005)
          and sli:orders:total:rate6h * 21600 > 100
        labels: { severity: page }
      - alert: OrdersBudgetSlowLeak
        expr: |
          sli:orders:error_ratio:rate3d > 0.005
          and sli:orders:error_ratio:rate6h > 0.005
        labels: { severity: ticket }
```

The last line of the first two is the fix for the 3 a.m. page: **at least 50 orders in the hour** (100 in six hours). One failure in five night-time orders is a burn rate of 0.2 ÷ 0.005 = 40, far over 14.4, but it's one customer, who retried. With so few events, a ratio says almost nothing. The slow-leak alert still notices if night failures add up over three days.

Now **remove** Observability 3's "error rate over 2%" and "p95 over 1 s" alerts. The SLO alerts replace them. Keep the cause alerts (outbox stuck, dead letters, breaker open, worker threads saturated from Profiling) at `severity: ticket`, each with a runbook: they explain a burn, or warn before one.

## Step 6: showing the budget
<!-- bite: 98050f9d-f740-44cf-b859-fb5ed8e5006e -->

One dashboard panel per SLO answers the question everyone has: **how much budget is left this month?**

```text
1 - (
  (1 - sli:orders:good:rate30d / sli:orders:total:rate30d)   # the error ratio over 30 days
  / 0.005                                                      # ÷ the allowed ratio
)
```

At 1.0 nothing is spent; at 0 the month's budget is gone; below 0 the SLO is broken. Put it at the top of the main dashboard, look at it before every release, and read it in a monthly review: which incidents spent the most, and what would stop them happening again?

## The Python in this lesson
<!-- bite: 5e5320fa-bcdb-4852-b2fa-d9f8e8ae7cd6 -->

1. **Buckets as SLO thresholds**: histogram boundaries `[..., 0.3, ..., 0.8, ...]` are chosen so "good" (≤300 ms menu, ≤800 ms order) is a bucket count, not an interpolation guess. Bucket lists are API contracts with the SLO page: change them together.
2. **Recording rules over repeated queries**: the ratio math runs once server-side every evaluation interval; dashboards and alerts read precomputed series, identically, forever.
3. **`payment_settle_delay_seconds` histogram**: observed inside `settle` as `now − paid_at` from Paystack's payload. The SLI is measured at the moment the promise completes, not approximated from request logs.
4. **Minimum-count guards in PromQL**: `total:rate1h * 3600 > 50` converts a rate back to a count. Ratios over tiny samples are noise with scary multipliers (1 in 5 = burn 40).
5. **Long+short window AND**: `rate1h` proves damage, `rate5m` proves it's still happening. Either alone misfires (stale damage pages after recovery; short spikes page on nothing).

## Your project so far
<!-- bite: be49ce91-0efa-481b-8740-b0ae089fdba2 -->

```text
mama-put/
└── ops/
    ├── SLO.md                  ← NEW: the three SLIs, targets, budget policy (agreed, written)
    ├── prometheus.yml          ← gains rule_files
    └── rules/
        ├── slo.yml             ← NEW: recording rules (totals, good, error ratio per window)
        └── alerts.yml          ← NEW: burn-rate alerts (page/page/ticket) with runbooks
    (app change: histogram buckets gain 0.3 and 0.8; settle observes settle delay)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 019a1a00-f650-4a3d-86b1-8e21e866e431 -->

1. **CPU/memory SLOs.** Those are causes. SLOs measure what customers felt; causes get dashboards and tickets.
2. **Targets nobody can afford.** 99.99% buys invisible reliability at visible cost. Agree targets with the business, in writing, *before* an outage.
3. **Buckets that can't express the SLO.** "Within 800 ms" over buckets `[0.5, 1]` is a guess dressed as a measurement. Put thresholds on bucket edges.
4. **Burn alerts without minimum counts.** One failure in five night orders is burn 40. Guard with attempt counts.
5. **Budget spent, nothing changes.** The budget only works with the pre-agreed policy: spent budget stops features until it recovers.

## Check your understanding
<!-- bite: 0caeb395-d89a-44ad-b09b-9c56ed76bd66 -->

Try each one before you open the answer.

1. <!-- q: exact id="1c35e441" answer="300" -->
   At 60,000 order attempts/month and a 99.5% SLO, the error budget is how many bad orders?

   <details><summary>Answer</summary>

   300: (1 − 0.995) × 60,000 = 0.005 × 60,000 = 300. That's the month's whole allowance of failed-or-slow orders.

   </details>

2. <!-- q: exact id="395008ad" answer="10" accept="ten" -->
   Right now 5% of order attempts are bad. Against the 99.5% SLO, what is the burn rate?

   <details><summary>Answer</summary>

   10 (0.05 ÷ 0.005). At that pace the budget is gone in 720 ÷ 10 = 72 hours, three days, not a month.

   </details>

3. <!-- q: open id="c3e19215" -->
   Why does the fast-burn alert require *both* a 1-hour window over threshold *and* a 5-minute window over threshold, plus 50 orders?

   <details><summary>Answer</summary>

   Long window proves real damage (2% of budget/hour at burn 14.4); short window proves it's still happening, so the alert clears soon after recovery instead of an hour late. The count guard stops 1-in-5 night orders (burn 40 on paper) from paging a human over one customer.

   </details>

4. <!-- q: mcq id="53708679" -->
   A `422 kitchen-full` response to an order attempt: good or bad for the orders SLI?

   - [x] Good: the system answered correctly and fast; shed 5xx requests are the bad ones
   - [ ] Bad: any non-201 fails the SLI
   - [ ] Bad: the customer didn't get food
   - [ ] Excluded from the SLI entirely

   <details><summary>Answer</summary>

   Good. The SLI measures *our* reliability (didn't fail on our side, answered within 800 ms). A truthful 422 is the system working; a shed 503 is the system failing the customer.

   </details>

5. <!-- q: gap id="b5aa0857" answers="bucket" -->
   For "within 800 ms" to be countable from a histogram, 0.8 must sit on a bucket ___ edge in the histogram definition.

   <details><summary>Answer</summary>

   A bucket boundary (`le="0.8"`): histograms only count "at or under" their edges, so SLO thresholds go *on* edges (0.3 and 0.8 were added for exactly this).

   </details>

## Practice
<!-- bite: e807a6ad-0461-4432-b433-960deef35e5e -->

1. Write `ops/SLO.md` with Mama (the three SLIs, targets, budget policy), adjust the histogram buckets, and add the recording rules + burn alerts.
2. Drill: make the fake Paystack shed orders for 10 minutes in the load environment and watch which alert fires first, and how much budget the panel says it spent.

**Done when** the budget panel shows a number between 0 and 1 that moves under the drill; the fast-burn alert pages only with ≥50 orders in the hour; a 5%-failure drill reports burn ≈10; and the old Observability 3 threshold alerts are gone, replaced by burn alerts with minimum counts.

## Before moving on
<!-- bite: bf25f7ec-977d-42c5-9b62-44c6cd12a4b1 -->

Reliability now has numbers with names: three customer SLIs, a 300-order monthly budget, burn-rate alerts that page at 2%-per-hour damage and stay silent for one customer's bad night.

Promises are cheap, though. Part 2 breaks the defences on purpose, a hanging Paystack, a slow database, a vanished cache, a stopped notifications service, and checks whether the promises survived.

**Next:** [[backend/frameworks/flask/08-production/082-slos-and-chaos-2|SLOs and Chaos 2: Breaking Things on Purpose]]. Experiments that find what the defences missed.

## Related
<!-- bite: b780de43-4b72-4cf8-b97e-cbe8e40986bb -->

- [[backend/frameworks/flask/08-production/080-load-testing-2|Previous: Load Testing 2]]
- [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]] — the histograms these SLIs are counted from
- [[backend/frameworks/flask/08-production/077-observability-3|Observability 3]] — the cause alerts kept as tickets under these

## About this lesson
<!-- bite: ce27c9a4-118c-42ae-ad27-db53e88db8ee -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]] in Flask idiom, and not run. Adaptations pinned: SLIs are customer-shaped in this subject's route shapes (orders mounted once, so the recording-rule regexes match `/orders` and `/orders/<int:order_id>/payments`; menu SLI over the current `/v2` mounts); histogram buckets gain the SLO edges 0.3/0.8 in the hand-rolled registry; burn-rate alerts (14.4×1 h = 2% page, 6×6 h = 5% page, 1×3 d = 10% ticket, each long+short window with minimum attempt counts) replace Observability 3's rough thresholds, with Profiling's worker-saturation alert kept as a ticket cause. The budget arithmetic (300 of 60,000, burn 10 ⇒ 72 hours, 1-in-5 = burn 40) is asserted in the diagram script. No new routes: the pin stays **60**. Live risks queued: Prometheus label-regex behaviour against Werkzeug templates containing angle brackets, settle-delay observability for the verify-call path, and alert evaluation latency in local Prometheus.
- **Level:** Advanced. Lesson 81, part 1 of 2 on SLOs and chaos, in [[backend/frameworks/flask/index|Flask]]. Covers choosing customer-shaped SLIs, SLO targets and the error budget arithmetic (300 of 60,000), measuring SLIs from histogram buckets at the thresholds with recording rules, burn-rate alerts with long+short windows and minimum counts, and showing remaining budget.
