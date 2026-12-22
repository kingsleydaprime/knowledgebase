---
id: 53d4dfb2-0494-48ac-9498-949d42132be3
---

# SLOs and Chaos 1: How Reliable Is Reliable Enough

**An SLI (service level indicator) is a measurement of what customers experience, such as the share of orders placed successfully and quickly.**

## Before you start
<!-- bite: be73feaa-a89d-47da-850f-c9577f702b50 -->

You should have:

1. Prometheus and the HTTP histogram from [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]].
2. The first alerts from [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]], and the load tests from [[backend/frameworks/net-http/08-production/081-load-testing-2|Load Testing 2]].

The ideas are taught in the core's [[backend/14-production-engineering/04-slos-and-slis/index|SLOs and SLIs]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Choose SLIs for Mama Put that measure what customers feel.
2. Set SLOs and turn them into an error budget, in orders.
3. Write Prometheus recording rules that measure them.
4. Alert on how fast the budget is burning, so real problems page and blips don't.

## What SLIs, SLOs and error budgets are
<!-- bite: 001b6b5e-1510-49d7-9218-6dfba7488ac9 -->

Observability 3's alert woke Kemi at 3:12 a.m. because one order in five failed: there were five orders that hour. The same week, 1% of lunchtime orders quietly failed every day, and no alert fired at all. Both alerts were "correct". So what should the target be, and when is a problem worth waking someone for? **An SLO (service level objective) is the target for it over a period, such as 99.5% over 30 days. The error budget is the gap: the failures the target allows, which the team can spend on deploys and experiments, and must protect when it runs low.**

Nothing is 100% reliable, and trying for 100% would stop every deploy. The question is how much failure customers will tolerate, measured the way they feel it.

This is part 1 of 2. This part sets the targets and the alerts. [[backend/frameworks/net-http/08-production/083-slos-and-chaos-2|SLOs and Chaos 2]] breaks things on purpose, and uses these targets to decide whether the system coped.

## Where we stopped
<!-- bite: 1549f41b-ca63-41db-863c-d2290178c5c7 -->

Observability 3's alerts were rules of thumb: more than 2% of requests 5xx for 5 minutes, p95 over 1 second for 10 minutes. Two problems showed up in their first month:

1. **At night they fire on almost nothing.** With five orders an hour, one failure is 20% of that hour's orders. Kemi was woken for one customer, who had already retried and succeeded.
2. **By day they miss slow damage.** 1% failing all lunchtime never reaches 2%, so nothing fires, yet over a month that's hundreds of failed orders.

Neither rule asks the real question: **at this rate, will we let customers down more than we promised this month?**

## Think of it like this
<!-- bite: f97ff8b5-a980-4b90-afbb-435c6b298ce3 -->

Mama promises her regulars: "In a month, I won't get more than one order in two hundred wrong." With about 2,000 orders a day across her branches, that's 60,000 a month and a budget of 300 mistakes.

If she gets three orders wrong on a Monday, she doesn't panic. Three out of 300 is fine. If she gets sixty wrong before 1 p.m. on Monday, she stops and finds out why, right now: at that pace the whole month's 300 are gone by Friday. **Not how many mistakes, but how fast they're being made.**

**Where the picture stops working.** Mama counts her mistakes by hand. Prometheus counts every request, and can work out the pace over the last five minutes, the last hour, and the last three days, all at once.

## Terms used in this lesson
<!-- bite: bcae1b72-292e-48b1-ac8b-0751acbc783b -->

1. **SLI**: This is a measurement of customer experience, as good events ÷ all events: good orders ÷ all order attempts.
2. **SLO**: This is the target for an SLI over a period: 99.5% over 30 days.
3. **Error budget**: This is how many bad events the SLO allows in the period: 0.5% of the month's orders.
4. **Burn rate**: This is how fast the budget is being spent, compared with spending it evenly over the period. A burn rate of 1 spends exactly the budget in 30 days; 10 spends it in 3.
5. **Recording rule**: This is a Prometheus query that is worked out every 30 seconds or so and saved as a new series, so dashboards and alerts read it cheaply.

## Step 1: choosing SLIs
<!-- bite: 555941c0-a0ae-497d-9b24-d2b7e5de4b64 -->

An SLI should be something a customer would notice and care about, measured as close to them as you can. Three for Mama Put:

1. **Placing an order.** Of all `POST /v2/orders` and `POST /v2/orders/{id}/payments` requests, the share that **didn't fail on our side** (not 5xx) **and** answered within **800 ms**. A `422 kitchen-full` or `422 sold-out` counts as good: the system did its job and told the truth. A `503` from Load Testing 2's shedding counts as bad: the customer couldn't order.
2. **Seeing the menu.** Of all `GET /v2/menu` and `GET /v2/menu/{id}`, the share not 5xx and within **300 ms**.
3. **Payments settling.** Of all payments Paystack says succeeded, the share we marked paid within **2 minutes**, from the webhook or from our own verify call ([[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]]). A payment we never notice means food cooked late, or not at all, for money already taken.

Not on the list: CPU, memory, the outbox backlog, Redis. Those are **causes**. They stay on dashboards and as tickets (Observability 3's table), but they don't define reliability. A busy CPU with happy customers is a good day.

## Step 2: the targets and the budget
<!-- bite: 9b81ead8-b29e-4b69-bc9f-571909384218 -->

| SLI | SLO over 30 days | Roughly allows |
|---|---|---|
| Placing an order | 99.5% | 300 bad of 60,000 attempts |
| Seeing the menu | 99.9% | 1 in 1,000 slow or failed |
| Payments settling | 99.9% within 2 minutes | 1 in 1,000 late |

Why 99.5% for orders and not 99.99%? Each extra nine costs a great deal (more copies, more on-call, slower releases), and customers on Lagos mobile networks already see their own connection fail more often than one in 200. A target above what customers can notice buys nothing. Payments get a stricter target because a late one means money taken and no food.

![30 days, about 60,000 orders, SLO 99.5% placed successfully: the budget is 300 failed orders; 5% failing is a burn rate of 10 and spends the whole month in 3 days](../../../images/nh-error-budget.svg)

The budget is what makes the SLO useful. **While there's budget left**, the team can deploy on a Friday, run part 2's chaos experiments, and try the risky migration. **When it's spent**, the agreed policy kicks in: no new features until the SLI recovers, and the next week goes on whatever spent it. Write that policy down in `deploy/SLO.md`, and agree it with Mama before you need it, not during an outage.

## Step 3: measuring the SLIs
<!-- bite: e46f5fe3-ede4-4a30-9437-6b655b74054e -->

The order SLI needs "not 5xx, and answered within 800 ms" counted from Observability 2's histogram. Two changes to `HTTPMetrics` first. The duration histogram today is labelled by `route` only, so it cannot tell a fast 200 from a fast 500; it gets a `code` label beside `route` (the set stays small: routes × a handful of status codes). And a histogram can only count "at or under" one of its **bucket boundaries**, and the buckets were `[.005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5, 10]`: no 0.3, no 0.8. So:

```go
duration: f.NewHistogramVec(prometheus.HistogramOpts{
	Name:    "http_request_duration_seconds",
	Help:    "How long HTTP requests took, by route and status code.",
	Buckets: []float64{.005, .01, .025, .05, .1, .25, .3, .5, .8, 1, 2.5, 5, 10}, // 0.3 and 0.8 are SLO thresholds
}, []string{"route", "code"}),
```

and the `Observe` call picks up the code it already records:

```go
m.duration.WithLabelValues(route, strconv.Itoa(sr.status)).Observe(time.Since(start).Seconds())
```

Then recording rules in `deploy/rules/slo.yml` turn raw counts into one SLI series per window. Note the `route` label in Go is the pattern `r.Pattern` matched, method included — `"POST /v2/orders/{id}/payments"` — so the method needs no label of its own:

```yaml
groups:
  - name: slo-orders
    rules:
      - record: sli:orders:total:rate5m
        expr: sum(rate(http_request_duration_seconds_count{route=~"POST /v2/orders|POST /v2/orders/\\{id\\}/payments"}[5m]))
      - record: sli:orders:good:rate5m
        expr: sum(rate(http_request_duration_seconds_bucket{route=~"POST /v2/orders|POST /v2/orders/\\{id\\}/payments", code!~"5..", le="0.8"}[5m]))
      - record: sli:orders:error_ratio:rate5m
        expr: 1 - sli:orders:good:rate5m / sli:orders:total:rate5m
      # the same three for 30m, 1h, 6h and 3d windows
```

The payments SLI comes from a new histogram alongside Observability 2's business counters: `mamaput_payment_settle_delay_seconds`, the time from Paystack's `paid_at` to the moment `Settle` marked the payment paid, with a bucket at 120. `Settle` observes it when it sees the payment (`Seen.PaidAt` from [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]] is already in hand). And a small job in the worker counts, every minute, Paystack payments older than 2 minutes that we still haven't marked paid, because a payment we never heard about never reaches `Settle` at all. [[backend/frameworks/net-http/05-what-real-products-need/044-payments-and-webhooks-5|Payments and Webhooks 5]]' reconciliation catches those the next morning; this counts them in minutes.

Add the rule file to Prometheus (`rule_files: ["/etc/prometheus/rules/*.yml"]` in `deploy/prometheus.yml`, with `deploy/rules/` mounted beside it), and Prometheus works the rules out every 30 seconds.

## Step 4: burn rates
<!-- bite: 8bc65e36-f0a2-49ea-bb04-7800ab376614 -->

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

1. **Burn rate 14.4 over 1 hour**: 14.4 × 1 ÷ 720 = **2%** of the month gone in one hour. At that rate the month lasts 50 hours. Page someone now.
2. **Burn rate 6 over 6 hours**: 6 × 6 ÷ 720 = **5%** gone. Page.
3. **Burn rate 1 over 3 days**: 1 × 72 ÷ 720 = **10%** gone, slowly. That's a ticket for working hours, not a phone call at night.

## Seeing the three alerts
<!-- bite: 035d930e-735f-41ed-86dd-48260f64356e -->

Each alert, how much of the month it means, and the low-traffic rule that stops the 3 a.m. page.

![Three burn-rate alerts: 14.4 times too fast for 1 hour spends 2% of the month and pages; 6 times for 6 hours spends 5% and pages; once for 3 days spends 10% and opens a ticket; each also needs the short window still burning, and at least 50 orders in the hour, because 1 failure in 5 night orders is a burn of 40](../../../images/nh-burn-alerts.svg)

## Step 5: the alert rules
<!-- bite: cbd87184-dbc8-4ae1-88cc-55d80a751c26 -->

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
          runbook: "deploy/runbooks/orders.md"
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

The last line of the first two is the fix for Kemi's 3 a.m. page: **at least 50 orders in the hour** (100 in six hours). One failure in five night-time orders is a burn rate of 0.2 ÷ 0.005 = 40, far over 14.4, but it's one customer, who retried. With so few events, a ratio says almost nothing. The slow-leak alert still notices if night failures add up over three days.

Now **remove** Observability 3's "error rate over 2%" and "p95 over 1 s" alerts from `deploy/alerts.yml`. The SLO alerts replace them. Keep the cause alerts (`EventsStuck`, `PaymentMismatch`, Profiling's `CPUSaturated`) at `severity: ticket`, each with a runbook: they explain a burn, or warn before one.

## Step 6: showing the budget
<!-- bite: c7e1772b-71b8-4824-aa8a-8742689d8912 -->

One dashboard panel per SLO answers the question everyone has: **how much budget is left this month?**

```text
1 - (
  (1 - sli:orders:good:rate30d / sli:orders:total:rate30d)   # the error ratio over 30 days
  / 0.005                                                      # ÷ the allowed ratio
)
```

At 1.0 nothing is spent; at 0 the month's budget is gone; below 0 the SLO is broken. Put it at the top of the main dashboard, look at it before every release, and read it in a monthly review: which incidents spent the most, and what would stop them happening again?

## The Go in this lesson
<!-- bite: 560c8fcc-491d-4385-97a2-3dffb24d6c07 -->

Only two lines of Go changed, both in Observability 2's `metrics.go`: a `code` label on the duration histogram, and two buckets (0.3 and 0.8) at the SLO thresholds. Two things about the YAML are worth knowing:

1. **`{{ $value | humanizePercentage }}`**: Prometheus's alert templates fill in the value that made the alert fire, written as a percentage.
2. **`expr: |`**: the `|` keeps the line breaks, so a long rule stays readable.

And one Go-shaped trap in the recording rules: the `route` label is the mux pattern, braces and all, so the regex must escape them (`\\{id\\}`) or it matches nothing and the SLI reads a perfect, empty 100%.

## Your project so far
<!-- bite: ec1537cb-f763-45d1-9081-b65cb4409d9a -->

```text
mama-put/
├── deploy/
│   ├── SLO.md                           ← NEW: the three SLOs, the budget policy, who agreed it
│   ├── prometheus.yml                   ← rule_files: rules/*.yml
│   ├── alerts.yml                       ← the 2% and p95 rules removed; cause alerts become tickets
│   ├── rules/slo.yml                    ← NEW: recording rules per window, burn-rate alerts
│   └── runbooks/orders.md               ← NEW: what to check first when orders burn
└── internal/
    ├── obs/metrics.go                   ← code label on the histogram; buckets at 0.3 and 0.8
    └── payments/                        ← settle records the delay; a job counts unnoticed payments
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 345a989f-1b33-4c86-80ff-90f2499b0469 -->

1. **SLIs about the machine.** CPU and memory are causes. Measure what customers feel.
2. **100% as the target.** It forbids every change and every deploy. Pick what customers would notice.
3. **An SLO threshold that isn't a bucket.** A histogram can't count "under 800 ms" without a 0.8 bucket.
4. **Alerting on the error rate alone.** It pages for one failure at night and misses a slow leak by day. Alert on burn rate, with a long window, a short window and a minimum count.
5. **No budget policy.** A budget that changes nothing when it's spent is only a number.
6. **Forgetting the code label.** A histogram labelled by route alone cannot say "not 5xx", so the SLI quietly counts fast failures as good.

## Check your understanding
<!-- bite: 5dbab640-dd09-4294-bfe8-f24be72a17f3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6e31ce1f" -->
   A service handles 120,000 requests in 30 days, with an SLO of 99.9%. How many bad requests does its monthly budget allow?

   - [x] 120
   - [ ] 1,200
   - [ ] 12
   - [ ] 600

   <details><summary>Answer</summary>

   The allowed share is 1 − 0.999 = 0.001, and 0.001 × 120,000 = 120 bad requests in the month.

   </details>

2. <!-- q: mcq id="5f27e1c2" -->
   The SLO is 99.5%. Over the last hour, 3% of order attempts failed. What is the burn rate, and at that pace how long does a full month's budget last?

   - [x] Burn rate 6; about 120 hours
   - [ ] Burn rate 3; about 240 hours
   - [ ] Burn rate 0.6; about 1,200 hours
   - [ ] Burn rate 6; about 6 hours

   <details><summary>Answer</summary>

   0.03 ÷ 0.005 = 6. A burn rate of 1 lasts the month's 720 hours, so 6 lasts 720 ÷ 6 = 120 hours, five days.

   </details>

3. <!-- q: open id="d90cbfe6" -->
   A burn rate of 14.4 for one hour pages someone. What share of the month's budget has been spent in that hour, and why does that justify waking a person?

   <details><summary>Answer</summary>

   14.4 × 1 ÷ 720 = 2% of the month in one hour. At that pace the whole month's budget is gone in 50 hours, so waiting until morning could cost a large part of it; it's worth a person's sleep.

   </details>

4. <!-- q: open id="3e07acf9" -->
   At 3 a.m. there were 4 orders in the last hour and 1 failed. The SLO is 99.5%. What burn rate is that, and why doesn't Mama Put's fast-burn alert page?

   <details><summary>Answer</summary>

   1 ÷ 4 = 25% failing, so the burn rate is 0.25 ÷ 0.005 = 50. But the alert also needs at least 50 orders in the hour, and there were 4, so it doesn't fire. With so few orders the ratio says almost nothing; if night failures keep happening, the 3-day slow-leak alert opens a ticket.

   </details>

5. <!-- q: mcq id="35e22220" -->
   The order SLI counts requests "not 5xx, answered within 800 ms". The histogram's buckets are 0.25, 0.5, 1 and 2.5 seconds, labelled by route only. What must change?

   - [x] Add a 0.8 bucket and a `code` label, because a histogram can only count up to its bucket boundaries, and route alone can't exclude 5xx
   - [ ] Nothing: Prometheus works out 800 ms between the 0.5 and 1 buckets exactly
   - [ ] Change the SLO to 1 second, because 800 ms can't be measured
   - [ ] Use the average duration instead

   <details><summary>Answer</summary>

   Both. A bucket counts requests at or under its boundary; between 0.5 and 1 Prometheus could only guess. And without a status label, a fast 500 counts as "good" in the bucket. Changing the target to suit the buckets puts the tool before the customer.

   </details>

## Practice
<!-- bite: 3c21a576-5b19-4e29-85e4-523fc3411708 -->

1. Write `deploy/SLO.md` with the three SLOs, the budget policy, and who agreed it.
2. Add the `code` label and the 0.3 and 0.8 buckets, `mamaput_payment_settle_delay_seconds`, and the unnoticed-payments job.
3. Write the recording rules for 5m, 30m, 1h, 6h and 3d, and the three burn-rate alerts with their minimum counts. Remove the old 2% and p95 alerts.
4. Run Load Testing 1's lunch rush with the fake Paystack set to fail 10% of checkouts, and watch the burn rate and the alerts.

**Done when** the three SLIs show on a dashboard with budget remaining; during the 10%-failing lunch rush the fast-burn alert fires within a few minutes and stops within about five minutes of the failures stopping; a test with 4 orders and 1 failure in an hour fires nothing; and `deploy/SLO.md` is committed.

## Before moving on
<!-- bite: cf9dd241-fd4c-4cb0-917d-51827b90bf32 -->

Mama Put now has targets in customers' terms, a budget in orders, and alerts that page for real damage and stay quiet for one unlucky customer at night. The budget also says something new: there's room to take risks, as long as you measure what they cost.

Which raises a question about [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely]] 1–3's careful defences: deadlines, retries, the circuit breaker, the cache that falls through to Postgres. They've been written. Have they ever been seen working? What really happens to the order SLI when Postgres gets slow, Paystack hangs, or notifications stops?

**Next:** [[backend/frameworks/net-http/08-production/083-slos-and-chaos-2|SLOs and Chaos 2: Breaking Things on Purpose]]. Toxiproxy between the API and everything it depends on, and experiments that find what the defences missed.

## Related
<!-- bite: d0f29d16-8174-42b7-8792-6a83beb03ef1 -->

- [[backend/14-production-engineering/04-slos-and-slis/index|SLOs and SLIs]] in the core: 30 days of traffic, a budget 96% spent, and alerts compared
- [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|Site Reliability Engineering]]: SLOs, budgets and on-call as a practice
- [[backend/frameworks/net-http/08-production/081-load-testing-2|Previous: Load Testing 2]]
- [[backend/frameworks/express/08-production/081-slos-and-chaos-1|The same lesson in Express]] — the same budgets, with prom-client's method/status labels

## About this lesson
<!-- bite: c99206b6-81a6-4903-aa06-66e0f919f683 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 82, part 1 of 2 on SLOs and chaos, in [[backend/frameworks/net-http/index|net/http]]. Covers SLIs for placing orders, seeing the menu and payments settling, causes versus symptoms, SLOs and a budget in orders, a budget policy, a `code` label and histogram buckets at the SLO thresholds (the Go histogram in Observability 2 had neither), recording rules per window with mux-pattern route labels, burn rate and the share of the month it spends, the 14.4/6/1 multi-window alerts with a minimum count for quiet hours, replacing Observability 3's rule-of-thumb alerts, and a budget-remaining panel. Written against Prometheus 3; not run yet.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/08-production/081-slos-and-chaos-1|SLOs and Chaos 1 in Express]].
