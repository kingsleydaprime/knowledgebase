---
id: 983ae99a-61c9-472a-bf7e-60dd8a2dd6ff
---

# Error Handling and Retries

**Error handling in a workflow is deciding what happens when a step fails: retry it, send it down an error branch, or raise an alert.**

## What error handling is
<!-- bite: 627beb33-1e6a-452c-8700-4cf23cd11e25 -->

Which failure costs the most? Not the loud one. It's the workflow that **stopped running three weeks ago** and nobody noticed, because nothing was expected to arrive.

**A workflow that works is a demo. A workflow that fails correctly is a system.**

## Classify the failure before you retry
<!-- bite: 5d4d1059-a5a2-4a30-85ea-db9b20e914c6 -->

Retrying the wrong class of error wastes quota and hides bugs:

| Class | Example | Response |
|---|---|---|
| **Transient** | 503, timeout, connection reset | **Retry with backoff** |
| **Rate limit** | 429 | Retry, **honouring `Retry-After`** |
| **Permanent — their fault** | 404, 410 | Don't retry. Route to an error branch |
| **Permanent — your fault** | 400, 401, 422 | Don't retry. **Alert a human** |
| **Ambiguous** | Timeout *after* the request landed | **Retry only if idempotent** |

**That last row is the dangerous one.** A timeout doesn't tell you whether the operation happened. Retrying a non-idempotent action after a timeout is how a customer gets charged twice → [[ai-automation/03-connecting-apis-and-webhooks|note 03]].

## Retries done properly
<!-- bite: 7aa99397-3775-4f0f-b92c-3ebb822783fc -->

**Exponential backoff with jitter**, a maximum attempt count, and a cap:

```text
attempt 1:  wait 1s  ± random
attempt 2:  wait 2s  ± random
attempt 3:  wait 4s  ± random
give up  →  error branch
```

**Jitter is the part that gets omitted and is the part that matters at scale.** Without it, every workflow that failed during a provider outage retries in lockstep the instant it recovers — and knocks it over again. That's a **retry storm**, and it's how a brief outage becomes a long one → [[architecture/04-distributed-systems/index|distributed systems]].

**Cap total attempts.** Infinite retries against a permanently broken endpoint is a slow-motion denial of service against yourself, with a bill attached.

## The error branch
<!-- bite: 6cec1600-152a-4295-a2b8-8436874a7ac7 -->

n8n gives every node an **error output** and workflows an **error workflow** — a separate workflow that runs when this one fails.

**A useful error path does four things:**

1. **Capture context** — which workflow, which execution, which node, what input, what the error said
2. **Notify a human**, somewhere they'll see it
3. **Preserve the payload** so the work isn't lost — a database row, a queue, or a "failed" table
4. **Make replay possible** once the cause is fixed

**Point 3 is the one people skip**, and it's the difference between "we had an outage" and "we lost Tuesday's orders."

**A dead-letter table is the standard pattern** — the same idea as a message queue's DLQ, and worth having even at small scale.

## Alert on absence, not just presence
<!-- bite: 15fff955-feb5-4793-a120-c9b16ac0b34a -->

**The most valuable alert in this domain is the one for a workflow that didn't run.**

A failing workflow is loud. A workflow whose trigger quietly stopped — an expired OAuth token, a webhook the provider disabled after too many timeouts, a changed schedule — produces **no errors at all**. Everything looks green. The work simply stops.

**Two cheap defences:**

- **A heartbeat.** The workflow records a timestamp on each successful run, and a separate scheduled check alerts if it's stale
- **Volume alerting.** *"Fewer than 10 orders processed today"* catches what error alerting structurally cannot

**This is the same argument as symptom-based alerting in [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|SRE]]** — page on the user-visible outcome, not on internal causes. And it's the same instinct as **converting silent failure into loud failure** in [[systems-engineering/11-risk-and-failure-analysis|FMEA]]: the detection column, not the severity column, is usually what you can cheaply improve.

## Partial failure
<!-- bite: 034f71b0-3f74-43b8-ab93-466be3cd4bfc -->

**Item 47 of 100 fails. What should happen?**

There is no default answer — you must choose, and n8n makes you choose per node:

- **Stop the whole run** — right when items are related and a partial result is wrong
- **Continue, routing failures to the error output** — right for independent items. **Usually correct**, and it needs the failed items captured
- **Continue and ignore** — almost never right, and it's the setting that silently drops data

**The question that decides it: is this batch a transaction, or 100 independent jobs?** Sending 100 unrelated emails is the latter. Writing 100 rows that must be consistent is the former, and that probably wants a real database transaction rather than a workflow → [[databases/23-transactions-and-acid-1/index|transactions]].

## Timeouts
<!-- bite: f59a4680-09b4-49b3-a116-31c8e0b17152 -->

**Set one everywhere.** A node with no timeout can hang for the platform's maximum, holding a worker slot and blocking the queue.

Workflow-level timeouts matter too — a run that legitimately takes 10 minutes and one that's stuck look identical without one.

## Testing failure deliberately
<!-- bite: df9b01ae-f627-4214-8daa-97fabedc3954 -->

**You cannot claim a workflow handles errors if you've never seen it fail.** Cheap ways to check:

- Point a node at a deliberately wrong URL, or a bad credential
- Feed a malformed payload through the webhook
- Revoke a token and confirm the alert fires
- Send a duplicate webhook and confirm the idempotency check holds
- Return a 429 (many APIs have a sandbox that will)

**This is chaos engineering at the smallest possible scale**, and it takes twenty minutes → [[architecture/04-distributed-systems/15-testing-distributed-systems|testing distributed systems]] · [[systems-engineering/09-verification-and-validation|V&V]].

## Related
<!-- bite: cc3591e2-d738-4625-be9c-7c87c0f41fdf -->
- [[ai-automation/03-connecting-apis-and-webhooks|connecting APIs and webhooks]] — idempotency
- [[ai-automation/06-self-hosting-n8n|self-hosting]] — where the alerting runs
- [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|SRE]] — alerting philosophy
- [[devops/07-observability/index|observability]]

## About this lesson
<!-- bite: 98f2a138-32f8-40a3-a27e-e53171534f3a -->

**Level:** Intermediate. **Covers:** The difference between an automation and a production automation — and the failure mode that matters most is the silent one.

*Source: [reference] — written Aug 2026.*
