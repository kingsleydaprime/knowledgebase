---
id: 2f455eeb-7280-4ed7-a43f-8b74bc9ace39
---

# SLOs and SLIs: How Reliable Is Reliable Enough

**An SLI measures what customers experience, such as the share of orders answered successfully and quickly; an SLO is the target for it, such as 99.9% over 30 days; the gap between them is an error budget, and alerting on how fast that budget is burning catches real problems without waking anyone for blips.**

## What SLIs, SLOs and error budgets are
<!-- bite: 5b3d337e-5e04-4ce7-a438-4373b3c1908b -->

Mama Put's metrics can say the error rate is 0.4% right now. Is that bad? Nothing is ever 100% reliable, and chasing 100% would stop every deploy. The question is how much failure customers will put up with, measured the way they feel it.

A **service level indicator** (SLI) is that measure: here, the share of order requests that were *good*, meaning answered without a server error and within 300 ms. A **service level objective** (SLO) is the target: 99.9% good over the last 30 days. The difference is the **error budget**: 0.1% of requests may be bad. At 1,000 requests a minute, that's 43,200 bad requests in 30 days.

The budget turns reliability into a decision. While there's budget left, ship features and take risks. When it's nearly spent, slow down and fix things. And alerts can be about the budget: not "the error rate passed 1%", but "at this rate the month's budget will be gone in two days". This lesson works all of it out over 30 days of Mama Put's traffic with three incidents in it.

## Before you start
<!-- bite: 57f39234-a973-4cdf-9a36-27d90ee0c096 -->

You should have finished [[backend/14-production-engineering/03-distributed-tracing/index|Distributed Tracing]] and [[backend/14-production-engineering/02-observability-2/index|Observability 2]].

After this lesson you will be able to:

1. Define an SLI from what customers experience, and set an SLO for it.
2. Work out an error budget and how much of it is spent.
3. Work out a burn rate, and say what a burn rate of 14.4 means.
4. Write multi-window burn-rate alerts, and say why they beat a fixed threshold.

## Where we stopped
<!-- bite: 808144ec-cbae-4c5f-9677-d799cffb8afc -->

Metrics count requests by status and time them. Today `slo.ts` turns those counts into an SLI, a budget, burn rates and alerts. The lab builds 30 days of traffic, one entry per minute: 1,000 requests a minute, one bad request every 5 minutes as background, a 20-minute outage on day 10, a day of 0.9% failures on day 20, and a one-minute blip of 30% failures on day 25.

## Think of it like this
<!-- bite: 24a35db1-b103-4db9-bc58-1c4e55837801 -->

Mama Put promises: "no more than 1 plate in 1,000 comes out wrong this month." She serves about 43 million plates a month, so 43,200 wrong plates are allowed. That's her allowance.

One day the gas goes off for 20 minutes and every plate is wrong: 20,000 of the allowance gone in an afternoon. She needs to know straight away. Another day the new rice is slightly off and 9 plates in 1,000 come out wrong, all day. Nobody notices any one plate, but by evening 13,000 more of the allowance is gone. She needs to know by morning. And once, for one minute, a pot falls over. That's 300 plates, annoying, and not worth waking anyone up for.

**Where the picture stops working.** Plates are easy to count. Deciding what a "wrong" request is (an error? slower than what? which pages?) is the hard part, and the decision is about customers, not servers.

## Terms used in this lesson
<!-- bite: ce40f778-8783-4534-8724-49d2754c0560 -->

1. **SLI (service level indicator)**: This is a measure of what customers experience, as good events over all events, such as good orders over all orders.
2. **SLO (service level objective)**: This is a target for an SLI over a period, such as 99.9% over 30 days.
3. **Error budget**: This is how many bad events the SLO allows over its period: (1 − SLO) × all events.
4. **Burn rate**: This is how fast the budget is being used compared with "exactly on budget". A burn rate of 1 spends the budget exactly over the period.
5. **SLA (service level agreement)**: This is a promise in a contract, with a penalty. SLOs are usually stricter than any SLA.

## Step 1: the arithmetic
<!-- bite: b54e93af-59f5-4684-aab7-53d0214cedcf -->

Create `slo.ts`:

```ts
// One minute of traffic: how many requests, and how many were bad (a 5xx, or slower than the target).
export type Minute = { total: number; bad: number };

// The SLI: the share of requests that were good, over some minutes.
export function sli(m: Minute[]) {
  const total = m.reduce((t, x) => t + x.total, 0), bad = m.reduce((t, x) => t + x.bad, 0);
  return { total, bad, good: (total - bad) / total };
}

// The error budget: how many bad requests an objective (say 0.999) allows over these minutes, and how much of
// it has been spent.
export function budget(objective: number, m: Minute[]) {
  const { total, bad } = sli(m);
  const allowed = Math.round((1 - objective) * total);
  return { allowed, spent: bad, left: allowed - bad, spentShare: bad / allowed };
}

// Burn rate over the last `window` minutes up to minute `end`: how many times faster than "exactly on budget"
// bad requests are arriving. 1 means the budget runs out exactly at the end of the period; 14.4 means a
// 30-day budget would be gone in about 2 days.
export function burnRate(m: Minute[], end: number, window: number, objective: number) {
  const slice = m.slice(Math.max(0, end - window + 1), end + 1);
  const { total, bad } = sli(slice);
  return total === 0 ? 0 : (bad / total) / (1 - objective);
}

// Multi-window burn-rate alerts, as in Google's SRE workbook: a page when both the last hour and the last
// 5 minutes burn at more than 14.4 times the rate (fast and still happening), a ticket when both the last
// 6 hours and the last 30 minutes burn at more than 6 (slow but steady). Returns the minute each alert starts.
export function alerts(m: Minute[], objective: number) {
  const out: { minute: number; kind: "page" | "ticket" }[] = [];
  let paging = false, ticketing = false;
  for (let i = 0; i < m.length; i++) {
    const page = burnRate(m, i, 60, objective) > 14.4 && burnRate(m, i, 5, objective) > 14.4;
    const ticket = burnRate(m, i, 360, objective) > 6 && burnRate(m, i, 30, objective) > 6;
    if (page && !paging) out.push({ minute: i, kind: "page" });
    if (ticket && !ticketing && !page) out.push({ minute: i, kind: "ticket" });
    paging = page;
    ticketing = ticket;
  }
  return out;
}

// The alert most teams write first: page whenever the last 5 minutes' error rate passes `threshold`.
export function naiveAlerts(m: Minute[], threshold: number) {
  const out: number[] = [];
  let on = false;
  for (let i = 0; i < m.length; i++) {
    const { total, bad } = sli(m.slice(Math.max(0, i - 4), i + 1));
    const fire = bad / total > threshold;
    if (fire && !on) out.push(i);
    on = fire;
  }
  return out;
}
```

1. **`sli`** adds up good and bad over some minutes.
2. **`budget`** works out what the objective allows and what's been spent.
3. **`burnRate`** compares the bad share in a window with the allowed share: 1% bad against 0.1% allowed is a burn rate of 10.
4. **`alerts`** pages only when both a long and a short window burn fast: the long one shows it's serious, the short one shows it's still happening. A ticket is for slow, steady burns that can wait until morning.

**Done when** `slo.ts` exists.

## Step 2: the month's budget
<!-- bite: 07952844-4c95-45ed-9257-83f4a3ce4178 -->

Work out the SLI and the budget for the 30 days.

<details><summary>What you should see</summary>

43,200,000 requests, 41,607 bad, an SLI of about 99.904%: just inside the objective. The budget was 43,200 bad requests, 96% spent, about 1,600 left. The outage took 20,000, the slow day 12,960, the blip 300 and the background the rest. One more bad afternoon and the month is over its objective. That's the signal to spend next week on reliability, not features.

</details>

![The month's error budget of 43,200 bad requests: the outage used 20,000, the slow day 12,960, the background about 8,350 and the blip 300, leaving about 1,600](../../images/bo-budget.svg)

**Done when** you have the budget and what's left of it.

## Step 3: burn rates
<!-- bite: 505d0079-76d0-454c-8df5-86778a7634c8 -->

Work out the burn rate over the outage's first 5 minutes, and over 6 hours of the slow day.

<details><summary>What you should see</summary>

The outage: 1,000. Every request failing against 0.1% allowed. At that rate, the whole month's budget lasts 43 minutes. The slow day: about 9. At that rate, a 30-day budget lasts about 3 days. A burn rate of 14.4 sustained for an hour uses 2% of a month's budget; that's the usual line for paging someone.

</details>

**Done when** you have both burn rates.

## Step 4: alerts that match the damage
<!-- bite: 57d1b1ea-f20b-4a2c-9902-41e96d5eca01 -->

Run `alerts` over the month.

<details><summary>What you should see</summary>

Two alerts. A page at day 10, 14:00, the outage's first minute: both the 1-hour and 5-minute windows were burning far past 14.4. A ticket at day 20, about 04:00: four hours into the slow day, the 6-hour window's burn rate passed 6, which no one would have spotted from any single minute. Nothing for the blip: its 5-minute burn was high, but its 1-hour burn was only about 5.

</details>

![Burn rate over the month on a log scale: the outage spikes past the page line, the slow day sits above the ticket line for 24 hours, the blip is a thin spike that never fills the hour window](../../images/bo-burn.svg)

**Done when** you got exactly one page and one ticket.

## Step 5: the alert most teams start with
<!-- bite: f8387c52-dee2-432d-a174-dd20a968352e -->

Run the naive alert: page whenever the last 5 minutes' error rate passes 1%.

<details><summary>What you should see</summary>

It fires for the outage, fires for the blip (someone woken at 9 a.m. for a minute that fixed itself), and never fires for the slow day, which did 43 times the blip's damage, because 0.9% is under 1%. A fixed threshold is too sensitive to short noise and blind to slow damage. Budget-based alerts are tied to what customers lose.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py slos-and-slis/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** you've seen the naive alert miss the slow day.

## Step 6: your turn
<!-- bite: 6813e796-7ef0-4ff5-b320-e9154aa64bc6 -->

On your own, without the lab: write SLIs and SLOs for three Mama Put journeys: placing an order, loading the menu, and receiving the "order received" text. For each, say what counts as good, where you'd measure it, and the objective.

<details><summary>What you should see</summary>

One reasonable set. **Place an order**: good is a `2xx` or `4xx` (a customer's mistake isn't a failure) within 1 second, measured at the load balancer or gateway, so it includes everything behind; 99.9% over 30 days. **Load the menu**: good is a `2xx` within 300 ms; 99.5%, since it's cached and a retry is cheap. **Order text**: good is a text sent within 2 minutes of the order, measured from section 10's job table (job created to job done); 99%, because the SMS provider's own reliability caps it. Objectives come from what customers notice and what the business can afford, not from what the servers happen to do today; start a little below current performance and tighten later.

</details>

**Done when** each journey has a definition of good, a place to measure it and an objective.

## Check your understanding
<!-- bite: ca2bd4c0-99f1-4bfd-975b-80aab5c7af46 -->

Try each one before you open the answer.

1. <!-- q: exact id="b3bf60cc" answer="1000" -->
   An SLO of 99.9% over a period with 1,000,000 requests. How many bad requests does the error budget allow?

   <details><summary>Answer</summary>

   (1 − 0.999) × 1,000,000 = 1,000.

   </details>

2. <!-- q: mcq id="aeb3a6ca" -->
   Over the last hour, 2% of requests were bad, against an SLO of 99.9%. What's the burn rate?

   - [ ] 2
   - [x] 20
   - [ ] 0.02
   - [ ] 200

   <details><summary>Answer</summary>

   2% bad against 0.1% allowed is 0.02 ÷ 0.001 = 20 times the rate that would spend the budget exactly over the period.

   </details>

3. <!-- q: mcq id="e95f6413" -->
   Why does the page need both the 1-hour and the 5-minute window to burn fast?

   - [ ] to make alerts faster
   - [x] the long window shows the damage is serious, and the short one shows it's still happening, so blips don't page and alerts clear soon after a fix
   - [ ] Prometheus requires two windows
   - [ ] to save storage

   <details><summary>Answer</summary>

   The hour alone would keep paging for an hour after a fix; the 5 minutes alone would page for every blip.

   </details>

4. <!-- q: mcq id="d6ee07ed" -->
   The budget for the month is 90% spent with 10 days left. What should the team do?

   - [ ] nothing until it's 100%
   - [x] slow risky changes and put effort into the reliability problems that spent it
   - [ ] raise the SLO
   - [ ] lower the SLO so it's not spent

   <details><summary>Answer</summary>

   The budget exists to make this trade explicit. Changing the target because it was missed defeats it; a team can revise an SLO, but on purpose, not to hide a bad month.

   </details>

5. <!-- q: open id="ac0ffba4" -->
   The product manager asks for "100% uptime" for ordering. Explain why that's the wrong target, and how you'd agree on a better one.

   <details><summary>Answer</summary>

   100% is impossible to deliver, since providers, networks and the customer's own phone all fail sometimes, and aiming for it means never deploying, never experimenting and paying for redundancy everywhere, for a difference customers can't notice next to their own network's failures. Each extra nine also costs far more than the last. Agree on one by measuring what customers do: how often orders fail today, what a failure costs (an abandoned order, a support message), how often customers retry successfully. Pick a target slightly below today's performance so there's budget for change, such as 99.9% of orders succeeding within a second over 30 days, write down what happens when the budget runs out, and revisit it each quarter.

   </details>

## Before moving on
<!-- bite: fb07933a-12a6-44a4-991a-2e40261172af -->

The budget shows how much failure the system had. It doesn't show how much it would have under a failure that hasn't happened yet: a slow payment provider, a dead cache, a lost zone. [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]] makes those failures happen on purpose, to see whether the defences hold.

## Related
<!-- bite: 626ad603-d5b8-4f5a-bb58-264b5ccae02b -->

- [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|Site Reliability Engineering]]: SLOs and error budgets in an SRE practice.
- [[backend/14-production-engineering/02-observability-2/index|Observability 2]]: the counters SLIs are worked out from.
- [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|Dead-Letter Queues 2]]: an alert that's about customers, not servers.

## About this lesson
<!-- bite: 0bcc1650-d516-4f79-a150-b5ac35ae8d72 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 14.
- **Checked (once run):** the lab builds 30 days of per-minute counts at 1,000 requests a minute with the three incidents described and asserts: 43,200,000 requests and 41,607 bad; a budget of 43,200 at 99.9%, between 90% and 100% spent; a burn rate of 1,000 over the outage's first 5 minutes and between 8.5 and 9.5 over 6 hours of the slow day; exactly one page, within 2 minutes of the outage starting, and one ticket, within 5 hours of the slow day starting; the naive 1% alert fires for the blip and not during the slow day. The alert times were also checked by simulating the same rules separately (page at day 10 14:00, ticket at day 20 03:57). Step 6 is the learner's own and isn't in the lab.
