---
id: e3c0777c-069c-4c45-9260-4d8eb2689f61
---

# Chaos Testing: Breaking Things on Purpose

**Chaos testing makes a dependency slow, flaky or dead on purpose, while you watch, to find out whether the defences you think you have actually hold: timeouts so a slow dependency can't hold every request, retries for brief failures, and a circuit breaker so a dead dependency isn't hammered.**

## What chaos testing is
<!-- bite: 953653ba-e78d-4952-9f72-88921298c2fd -->

Every service in this course depends on others: orders on payments, payments on a card provider. Each dependency will, some day, be slow, fail some calls, or be gone. The code usually has some defence against that, written once and never seen working. **Chaos testing** makes those failures happen deliberately, in a test or in a controlled slice of production, and measures what customers would see.

Three defences matter most. A **timeout** puts a limit on how long a call may take, so a dependency that answers in 30 seconds doesn't hold every request for 30 seconds. **Retries** try again after a brief failure, waiting longer each time. A **circuit breaker** notices a dependency is failing and stops calling it for a while, failing at once instead, which protects both the caller's customers and the struggling dependency.

This lesson puts a chaos proxy between orders and payments and turns on latency, failures and a full outage, one at a time.

## Before you start
<!-- bite: c08efae4-7224-46f6-8e4f-d13cda428f28 -->

You should have finished [[backend/14-production-engineering/04-slos-and-slis/index|SLOs and SLIs]], and retries from [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]].

After this lesson you will be able to:

1. Inject latency, errors and outages into a dependency with a proxy.
2. Bound a call with a timeout, and say what it costs.
3. Retry safely, and explain why retries alone make an outage worse.
4. Write a circuit breaker and watch it open, half-open and close.

## Where we stopped
<!-- bite: 2ff5c756-3b30-4445-a2fc-7aadd18fcae8 -->

`ops/` has logs, metrics, traces and SLOs. Today `chaos.ts` adds `chaosProxy` and three defences: `withTimeout`, `withRetries` and `breaker`. The lab puts the proxy in front of a payments service that normally answers in 20 ms.

## Think of it like this
<!-- bite: 13dfe010-0028-449e-bb93-dabcd5c6c341 -->

The kitchen sends a boy to the market for pepper. Usually he's back in five minutes. One day the market is jammed and he takes an hour, and every order waiting for pepper waits an hour. So Mama Put says: "if you're not back in ten minutes, come back without it, and we'll tell customers there's no pepper today."

Sometimes the pepper seller is just away from her stall for a moment. So the boy waits a minute and tries again, then two minutes, before giving up.

And when the market has burned down, sending boy after boy, each trying three times, just fills the road with boys. So after five boys come back empty-handed, Mama Put stops sending anyone for half an hour, then sends one to check.

**Where the picture stops working.** Mama Put can see the market is burned. A program can't; it only knows calls are failing. The breaker's rules are its way of guessing.

## Terms used in this lesson
<!-- bite: 67917577-7af5-49f4-bbb6-02b1cde8c68b -->

1. **Chaos testing**: This is causing failures on purpose to check the system copes. Also called chaos engineering or fault injection.
2. **Timeout**: This is the longest a call may take before the caller gives up on it.
3. **Retry with backoff**: This is trying a failed call again after a wait that grows each time, with some randomness called jitter.
4. **Circuit breaker**: This is a wrapper that stops calling a failing dependency for a while, failing at once instead. Its states are closed (calling), open (not calling) and half-open (trying one call).
5. **Retry storm**: This is retries multiplying the load on a dependency that's already failing, making it fail harder.

## Step 1: the proxy and the defences
<!-- bite: 13a8925c-c05a-45d6-bab6-5160537d56aa -->

Create `chaos.ts`:

```ts
import { createServer, request } from "node:http";
import type { AddressInfo } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A proxy that sits between a service and its dependency and makes the dependency misbehave on purpose:
// slow by `latencyMs`, failing a share `failRate` of calls with 503, or `down` entirely. Tools like Toxiproxy
// do this in real systems. It counts every call that reaches it.
export async function chaosProxy(target: string) {
  const faults = { latencyMs: 0, failRate: 0, down: false, calls: 0 };
  const server = createServer(async (req, res) => {
    faults.calls++;
    if (faults.down) { req.socket.destroy(); return; }
    await sleep(faults.latencyMs);
    if (res.destroyed) return;                                // the caller gave up while we slept
    if (Math.random() < faults.failRate) { res.statusCode = 503; res.end(); return; }
    const t = new URL(req.url!, target);
    const upstream = request(t, { method: req.method, headers: req.headers }, (a) => { res.writeHead(a.statusCode!, a.headers); a.pipe(res); });
    upstream.on("error", () => { res.statusCode = 502; res.end(); });
    req.pipe(upstream);
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  return { url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`, faults, close: () => server.close() };
}

// The defences, each one a wrapper around a call.

// Give up after `ms`, instead of waiting as long as the dependency takes.
export async function withTimeout(url: string, ms: number) {
  const r = await fetch(url, { signal: AbortSignal.timeout(ms) });
  if (!r.ok) throw new Error(`status ${r.status}`);
  return r;
}

// Try again on failure, waiting longer each time with some randomness (jitter) so callers don't retry in step.
// Only for calls that are safe to repeat.
export async function withRetries<T>(call: () => Promise<T>, retries: number, baseMs = 20) {
  for (let attempt = 0; ; attempt++) {
    try { return await call(); }
    catch (e) {
      if (attempt === retries) throw e;
      await sleep(baseMs * 2 ** attempt * (0.5 + Math.random()));
    }
  }
}

// A circuit breaker: after `threshold` failures in a row it opens, and calls fail at once without reaching the
// dependency. After `coolMs` it lets one call through (half-open): success closes it, failure opens it again.
export function breaker(threshold: number, coolMs: number) {
  let failures = 0, openedAt = 0, state: "closed" | "open" | "half-open" = "closed";
  return {
    get state() { return state; },
    async call<T>(f: () => Promise<T>): Promise<T> {
      if (state === "open") {
        if (Date.now() - openedAt < coolMs) throw new Error("circuit open");
        state = "half-open";
      }
      try {
        const r = await f();
        failures = 0;
        state = "closed";
        return r;
      } catch (e) {
        failures++;
        if (state === "half-open" || failures >= threshold) { state = "open"; openedAt = Date.now(); }
        throw e;
      }
    },
  };
}
```

1. **`chaosProxy`** forwards calls to payments unless told to add latency, fail a share of calls, or drop connections.
2. **`withTimeout`** uses `AbortSignal.timeout`, so the request is actually cancelled, not just ignored.
3. **`withRetries`** doubles the wait each attempt and multiplies it by a random 0.5 to 1.5, so a thousand callers that failed together don't retry together.
4. **`breaker`** counts failures in a row. At the threshold it opens; after the cool-down, one call is let through to test the water.

**Done when** `chaos.ts` exists.

## Step 2: a slow dependency
<!-- bite: 186351e2-b416-40cf-93c9-5b4d04f517a5 -->

Add 2 seconds of latency and make 10 calls with no timeout, then 10 with a 300 ms timeout.

<details><summary>What you should see</summary>

No timeout: about 2,000 ms each. With the timeout: about 300 ms each, and all of them fail. The timeout didn't make payments work; it made orders fail in 300 ms instead of 2 seconds, which frees the connection, the memory and the customer. Without it, a slow dependency fills every connection pool and every worker in the caller, and one slow service takes down everything that calls it. Every call to another service should have a timeout, set from that service's normal p99 plus a margin.

</details>

![Payments slowed by 2 seconds: with no timeout each call waits 2,000 ms; with a 300 ms timeout each fails after 300 ms](../../images/bo-timeout.svg)

**Done when** the timeout bounded every call.

## Step 3: a flaky dependency
<!-- bite: cf52850c-c946-4c69-81da-dd6a72c60192 -->

Make 30% of calls fail. Make 200 calls once, and 200 with two retries.

<details><summary>What you should see</summary>

About 70% succeed with no retry, and about 97% with two: a call fails only if all three attempts fail, $0.3^3 = 0.027$. Retries turn brief, random failures into small delays. They're only safe for calls that can be repeated, a `GET` or a charge with an idempotency key, as in [[backend/12-microservices/07-sagas-2/index|Sagas 2]].

</details>

**Done when** retries lifted the success rate past 90%.

## Step 4: a dead dependency
<!-- bite: db291d27-29da-467d-880b-51f1ebd6c0d0 -->

Take payments down. Make 100 calls with retries alone, counting the calls that reach it. Then make 100 calls through a breaker that opens after 5 failures.

<details><summary>What you should see</summary>

Retries alone: 300 calls reached payments, three for every order, at the moment it can least cope. With the breaker: 15, the first 5 orders' three attempts each; then the breaker opened, and the other 95 orders failed in under 5 ms without calling payments at all. A payments service trying to restart under 3 times its normal load may never come back; with the breaker, it gets quiet.

</details>

![Payments down, 100 orders: with retries alone 300 calls reach it; with a breaker that opens after 5 failures, 15 do, and the rest fail at once](../../images/bo-breaker.svg)

**Done when** the breaker cut the calls to 15.

## Step 5: recovery
<!-- bite: d83565da-d461-4b28-8299-d3eb0b947de9 -->

Open a breaker, bring payments back, call straight away, then call again after the cool-down.

<details><summary>What you should see</summary>

Straight away: "circuit open", even though payments is fine, because the breaker can't know yet. After the cool-down: the half-open breaker lets one call through, it succeeds, and the breaker closes. If that one call had failed, it would have opened again for another cool-down. Breakers trade a little extra failure after a recovery for far less load during an outage.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py chaos-testing/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the breaker closed after the probe.

## Step 6: your turn
<!-- bite: 0117d061-d96a-4459-b874-636ae9776ed3 -->

On your own, without the lab: plan a chaos experiment for Mama Put's production on a quiet Tuesday morning: losing Redis, the cache from section 09. Write the hypothesis, what you'd measure, how you'd limit the damage, and how you'd stop it.

<details><summary>What you should see</summary>

Hypothesis: "if Redis is unreachable, menu pages still load from PostgreSQL within 500 ms, orders still succeed, and the order SLO's burn rate stays under 2." Measure: the SLIs from the last lesson, the menu route's p99, database CPU and connections, and error logs. Limit the blast radius: one copy of the API, or 5% of traffic, not everything; tell the team first; have someone watching. Stop condition: if the burn rate passes the paging line or database CPU passes 80%, end it at once, with the command written down beforehand (restore the network rule). Afterwards, write down what happened against the hypothesis and fix what didn't hold, such as a missing timeout on Redis calls or a cache stampede from [[backend/09-caching/03-cache-aside-2/index|Cache-Aside 2]]. Start in a staging environment; move to production once the experiments there stop surprising you.

</details>

**Done when** your experiment has a hypothesis, a measure, a limit and a stop.

## Check your understanding
<!-- bite: f8757979-88fb-4bb6-b7bf-8dbc71758bb4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd3ca108" -->
   Payments starts taking 30 seconds to answer, and orders calls it with no timeout. What happens to orders?

   - [ ] orders are 30 seconds slower and otherwise fine
   - [x] requests pile up waiting, filling connections and memory, until orders itself stops answering
   - [ ] payments' slowness doesn't reach orders
   - [ ] orders retries automatically

   <details><summary>Answer</summary>

   Every waiting request holds resources. Without a limit, a slow dependency becomes a failure of everything that calls it.

   </details>

2. <!-- q: exact id="e6aba88b" answer="99" -->
   A call fails 10% of the time, at random. With 1 retry (2 attempts in all), what percentage of calls succeed, to the nearest whole number?

   <details><summary>Answer</summary>

   A call fails only if both attempts fail: $0.1 \times 0.1 = 0.01$, so 99% succeed.

   </details>

3. <!-- q: mcq id="bd922922" -->
   Why add random jitter to retry waits?

   - [ ] to make tests harder
   - [x] so thousands of callers that failed at the same moment don't all retry at the same moment and fail again together
   - [ ] to make retries faster
   - [ ] the HTTP standard requires it

   <details><summary>Answer</summary>

   Without jitter, retries arrive in synchronised waves. Spreading them out lets a recovering dependency serve them.

   </details>

4. <!-- q: mcq id="796fb20c" -->
   A breaker is open. What does a call do?

   - [ ] waits for the dependency
   - [x] fails at once without reaching the dependency, until the cool-down ends and one trial call is allowed
   - [ ] retries three times
   - [ ] goes to a backup dependency automatically

   <details><summary>Answer</summary>

   Open means "don't call". A fallback (a cached answer, "payment pending") is something the caller can choose to do when the breaker says no.

   </details>

5. <!-- q: open id="ef1385f0" -->
   Mama Put's payments service was down for 10 minutes, but it took 40 minutes to recover, and the payments team says "every time we restarted, we were flooded". Explain what likely happened using this lesson's ideas, and the changes in the callers that would have helped.

   <details><summary>Answer</summary>

   A retry storm: each caller (orders, the gateway, the job workers) retried every failed call, probably without jitter, and possibly with clients retrying too, so a restarted payments service met several times its normal traffic at once and fell over again. Each failure made more retries. In the callers: put a circuit breaker on calls to payments, so after a few failures they stop calling and fail fast (or mark orders "payment pending" to retry later from a job); cap retries (one or two) with exponential backoff and jitter; set timeouts so waiting calls don't pile up; and retry at one layer only, not at the client, the gateway and the service. Payments itself can help by shedding load it can't handle with quick `503`s, but most of the cure is in the callers.

   </details>

## Before moving on
<!-- bite: d1071505-cbd5-45d6-871e-ef8711e2c17b -->

The defences hold, and the SLOs say how often things fail. The last question is why a service is slow when nothing is failing: which function eats the CPU, why the event loop stalls, why memory keeps growing. [[backend/14-production-engineering/06-profiling/index|Profiling]] measures that from inside the process.

## Related
<!-- bite: 0a55b7ba-1934-4abe-ab1f-ff7f40b62c14 -->

- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience Patterns]]: timeouts, retries, breakers and bulkheads as patterns.
- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]: retries at the load balancer, and why only for `GET`.
- [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]]: degrading a page when a dependency is down.

## About this lesson
<!-- bite: 97e0279d-a2fb-4b65-acae-6f73f1c560c6 -->

- **Level:** intermediate. Backend section 14.
- **Checked:** the lab runs payments (20 ms) and the chaos proxy in the test process and asserts: with 2 seconds of latency, the median call takes at least 2,000 ms with no timeout and under 400 ms with a 300 ms timeout; with 30% failing, between 55% and 85% of 200 calls succeed alone and over 90% with two retries; with payments down, 100 calls with retries reach it 300 times, and through a breaker opening after 5 failures 15 times, with the last 90 failing in under 5 ms and the breaker open; after recovery, a call straight away gets "circuit open" and one after the cool-down succeeds and closes the breaker. Step 6 is the learner's own and isn't in the lab.
