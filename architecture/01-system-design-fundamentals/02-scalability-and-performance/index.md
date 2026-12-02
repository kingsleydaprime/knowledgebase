---
id: 88a1fa75-0006-4a9b-881f-7dc53af0f4e5
---

# Scalability & Performance

Scalability is how well a system keeps working as more people use it, and performance is how fast it answers each person.

## Before you start
<!-- bite: 35ca26a5-6bef-48c0-9de1-73f975e2e808 -->

You can already:

- Run the five-step design method, including finding bottlenecks in step 5 → [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index|how to approach system design]].
- Explain Little's law: the number of requests in a system equals the arrival rate times the time each one stays → [[architecture/03-architectural-patterns/02-resilience-patterns/index|resilience patterns]] (helpful, not required).
- Run a TypeScript test file with Node 26 (`node --test`).

After this lesson you will be able to:

1. Tell a performance problem from a scalability problem by comparing latency under light and heavy load, and name the fix for each.
2. Read a latency distribution: work out p50, p95 and p99, and explain why the average misleads.
3. Predict how a server's response time grows with utilisation, and say why to keep servers well below full.
4. Find a system's bottleneck from its stages' capacities, and explain why adding machines has a ceiling.

**Study route:** sections 1–4 build the ideas. Stop at the predictions in section 5 and try them before reading on. Section 6 is the lab.

## What scalability and performance are
<!-- bite: 209b8413-de35-4110-a76b-d0eaa7b81d79 -->

Scalability and performance are about how a system copes with many users and how fast it answers.

A school results website that works fine for ten students can freeze when the whole school checks at once. This lesson shows how to measure speed and how to find the part that slows everything down.

## Think of it like this
<!-- bite: d17cd6eb-ed86-4929-a934-6e6e34f3f393 -->

A school canteen has one dinner lady. With five children in the queue, everyone is served in a minute; with fifty, the last child waits twenty. Her serving speed didn't change, but the queue did. If she's slow even with no queue, she needs a faster method, which is a **performance** problem. If she's quick alone but swamped at lunchtime, she needs help, which is a **scalability** problem. Adding a second server helps, until both are waiting on the one person who refills the trays. Then the trays are the bottleneck.

**Where the analogy stops working.** In a canteen you can see the queue. In a system it's hidden inside servers, connection pools and databases, so you only see it in the measurements, as the slow tail of response times. That's why this lesson leans on percentiles.

## 1. Why this exists
<!-- bite: 56c7a010-1814-4eae-a6b8-fd62408e3dd0 -->

An online shop runs a sale. Before it starts, checkout answers in about 45 milliseconds. An hour in, customers complain it takes seconds, and some give up. Someone says "the code is slow, let's optimise it", and someone else says "add more servers". They can't both be right, and each fix costs days. The first question decides which: **is checkout slow when it's quiet, or only when it's busy?** This lesson gives you the words and numbers to answer it, and to predict the next limit before the next sale finds it.

## Terms used in scalability and performance
<!-- bite: 82d3c3eb-56c3-4e65-9283-5999a58c24ef -->

1. **Performance**: This is how fast the system is for one request, when nothing else is competing for it.
2. **Scalability**: This is how well the system keeps its performance as load grows: more users, requests or data.
3. **Latency**: This is the time one request takes, from being sent to its answer arriving. It's measured in milliseconds.
4. **Throughput**: This is how many requests the system completes in a unit of time, such as requests a second.
5. **Percentile**: This is the value that a given share of measurements fall at or below. **p50**, also called the **median**, is the latency that half of requests beat. **p99** is the latency that 99% beat, so 1 in 100 requests is slower.

## More terms: the slow tail and how busy a server is
<!-- bite: 2c64fd5a-cece-4475-ba2e-17efe9734564 -->

These terms describe the slowest requests and how full a server is, and the two ways to grow.

6. **Tail latency**: This is the latency of the slowest requests, usually p99 or p99.9. It matters because a page making many calls waits for its slowest one, and busy users make many requests.
7. **Utilisation**: This is the share of time a server is busy. It equals the arrival rate times the time each request takes: 80 requests a second of 10 ms each keep a server 80% busy.
8. **Vertical scaling**: This is also known as **scaling up**. It means handling more load by moving to a bigger machine, with more processors and memory.
9. **Horizontal scaling**: This is also known as **scaling out**. It means handling more load by adding more machines and spreading the requests across them.

## More terms: what limits a system
<!-- bite: e00478ae-0e19-4df5-8629-d3807b73ab09 -->

These last terms name the things that stop a system from growing.

10. **Stateless server**: This is a server that keeps nothing about a user between requests, so any server can handle any request. Sessions and data live in a shared database or cache instead.
11. **Bottleneck**: This is the stage that limits the whole system's throughput, because every request passes through it and it runs out first.
12. **Contention**: This is machines or threads waiting for something only one can use at a time, such as a lock or a single database row.
13. **Coherence cost**: This is the work machines do to keep each other up to date, such as copying changes to each other. It grows with every pair of machines, not just with each machine.

## 2. Performance versus scalability
<!-- bite: b9882c97-2bba-41f8-9bf4-7a168652ece7 -->

A system can be fast for one user and collapse at 10,000, which is fast but doesn't scale. Or it can handle millions while each request is sluggish, which scales but performs badly. The diagnostic: **if latency grows as load rises, you have a scalability problem; if it's slow even under light load, you have a performance problem.** They need different fixes, so say which one you have.

- A **performance** problem is fixed by doing less work per request: a better query, an index, a cache, a faster algorithm. More servers won't help, because each request is still slow on its own.
- A **scalability** problem is fixed by adding capacity or removing the thing everyone waits for: more servers, splitting the load, removing a lock. Faster code helps only as much as it shortens the queue.

## 3. Latency, throughput, and why the average lies
<!-- bite: 2e2fd312-d01f-4a98-946e-841710e713d4 -->

**Latency** is the time for one request; **throughput** is how many complete a second. They interact. Batching raises throughput but adds latency, because the first item in a batch waits for the last. A queue smooths throughput at the cost of latency. Aim for the most throughput at an *acceptable* latency, not for either one alone.

## 3. Latency, throughput: an example of the average lying
<!-- bite: e1e7c0d4-b105-42a3-b0c1-9cfb9902e276 -->

This example shows how one average can hide the slow requests.

Latency is a distribution, not a number. Look at 1,000 requests where 98% take 40–60 ms and 2% hit something slow, such as a cold cache, a lock or a retry, and take 1.5–2.5 seconds:

```text
average   93 ms   ← describes no actual request
p50       50 ms   ← the typical request
p95       59 ms
p99    2,208 ms   ← 1 in 100 requests: over 2 seconds
```

The average is nearly double the typical request, yet far below what the unlucky 1% see. That's why service targets are written as percentiles: "p99 under 300 ms" ([[devops/07-observability/01-observability-fundamentals/index|observability]] covers measuring them). Tail latency matters more than it looks. A page that makes 20 calls has about an 18% chance that at least one of them is slower than p99 (1 − 0.99^20), and your most active users make the most requests.

To work out a percentile by the **nearest-rank method**: sort the measurements, and take the one at position ⌈p/100 × n⌉. For p99 of 1,000 measurements, that's the 990th smallest.

## 4. Why waiting explodes as a server fills up
<!-- bite: 8e48bbe3-8630-4256-acf3-71346f898560 -->

In words: a request's time in a server is its work plus its wait in the queue, and the wait grows faster and faster as the server gets busier. When requests arrive at random, as real traffic does, the classic model (called M/M/1) gives the average time in the server as the work time divided by the share of time the server is idle.

With $S$ for the time one request's work takes and $\rho$ (rho) for utilisation, from 0 to 1:

$$T = \frac{S}{1 - \rho}$$

## 4. Why waiting explodes: the numbers for 10 ms of work
<!-- bite: 6317bc9f-54ed-4da6-9435-cfbfbe67c3d7 -->

Here is the formula worked out for a request that needs 10 ms of work.

For a request with 10 ms of work:

```text
utilisation   50%    80%    90%    95%    99%    100%
average time  20 ms  50 ms  100 ms 200 ms 1 s    no limit
```

Going from 50% to 80% busy adds 30 ms; going from 90% to 99% adds 900 ms. The tail is worse still. In this model, p99 is about 4.6 times the average, so at 90% busy a 10 ms job has a p99 near half a second. That's why servers are run well below full, often at 50–70% at peak. The headroom isn't waste; it's what keeps the queue short. The lab simulates the server request by request and checks that it agrees with the formula.

The model assumes one server, random arrivals and random work times. A real server has several workers, so its curve stays flatter for longer and then rises more steeply near full. The shape, slow and then sudden, holds either way.

## Seeing the waiting curve
<!-- bite: ddf579c1-d2f6-491b-9abd-a8b73cef6534 -->

The curve stays flat while the server is half busy, then shoots up as it nears full. The orange dots are the numbers in the table above, and the green band is where servers are usually run at peak.

![Average time in a server against utilisation for 10 ms of work: 20 ms at 50 percent busy, 50 ms at 80, 100 ms at 90, 200 ms at 95 and 1 second at 99, with a green band from 50 to 70 percent marking where to run at peak.](../../images/sd-waiting-curve.svg)

## 5. Worked example: checkout during a sale
<!-- bite: 588de541-dece-4461-a7ba-e47e3d192793 -->

**The measurements.** Before the sale, checkout's p50 is 45 ms. During it, p99 is around 2 seconds.

**Predict before reading on.** Is this a performance or a scalability problem? What would you check next?

<details>
<summary>After your prediction</summary>

It's fast when quiet and slow when busy, so it's a **scalability** problem: more requests are waiting, not each one working longer. The next thing to check is utilisation: how busy each stage is during the sale.

</details>

## 5. Worked example: steps 1 to 3, utilisation and scaling out
<!-- bite: d039e7b9-c7c1-4e54-a451-a933c77c816b -->

The first three steps find how busy the server is and fix it.

**Step 1: find the utilisation.** Each checkout needs about 10 ms of a server's time, so one server can do at most 100 a second. During the sale, 95 a second arrive: 95% busy. The formula predicts an average of 200 ms, with a p99 several times that. That matches what customers see.

**Step 2: compare with a performance problem.** If instead each checkout needed 300 ms of work, the server would take 333 ms on average even at 10% busy. A second server would barely help (316 ms), because nothing is queueing. Only faster code would.

**Step 3: scale out.** A second server halves the load on each, to 47.5%, and the average drops to 19 ms. But that only works if any server can handle any request. Checkout keeps the basket in server memory, so a customer's second request might land on a server that doesn't have it. The basket has to move to a shared store first, which makes the servers **stateless**. That's the most important enabler of horizontal scaling.

## 5. Worked example: step 4, the next bottleneck
<!-- bite: dbb5dba9-a11c-4c08-baaf-9fe1364f423d -->

Once the servers are fixed, the next step looks at the whole checkout path.

**Step 4: find the next bottleneck.** Now look at the whole path:

```text
load balancer      50,000 a second
app servers         3,200 a second   (4 servers × 800)
database writes     2,000 a second   ← the bottleneck
```

Every checkout writes to the database, so the system handles 2,000 a second, however many app servers there are. Doubling them to eight changes nothing. The next sale's fix is in the database: batching writes, moving slow work to a queue, or splitting the data. Scaling is a sequence of finding the current bottleneck and relieving it, and each fix moves the bottleneck somewhere else.

## Seeing the bottleneck on the checkout path
<!-- bite: 6eac7194-9c47-4287-9c94-c2460eea267d -->

Each box is one stage a checkout passes through, with how many it can handle a second. The red box is the slowest stage, and it limits the whole path.

![The checkout path: customers to load balancer (50,000 a second) to four app servers (3,200 a second) to database writes (2,000 a second), outlined in red as the bottleneck that limits the whole path to 2,000 a second.](../../images/sd-checkout-bottleneck.svg)

## 6. Vertical versus horizontal scaling
<!-- bite: 8e82da63-5a20-472e-bf24-32da7f4daaec -->

There are two ways to handle more load:

| | Vertical (scale up) | Horizontal (scale out) |
|---|---|---|
| How | a bigger machine (more processors and memory) | more machines |
| Simplicity | simple: no code changes, no distribution | complex: needs [[architecture/02-building-blocks/01-load-balancing-and-proxies/index\|load balancing]], stateless servers, [[architecture/04-distributed-systems/index\|distributed-systems]] concerns |
| Ceiling | a hard limit: the biggest machine you can buy | much higher, but not unlimited (below) |
| Failure | a single point of failure | survives losing a machine |
| Cost | expensive at the top end | commodity hardware, but more of it |

**Start vertical**, because it's simpler and modern machines are huge; don't distribute before you must. **Scale horizontally when you hit the ceiling or need to survive a machine failing.** Horizontal scaling needs statelessness: application servers hold no per-user state, so any server can serve any request, and state lives in a shared [[architecture/02-building-blocks/03-databases-at-scale|database]] or [[architecture/02-building-blocks/02-caching/index|cache]].

## 6. Vertical versus horizontal scaling: why adding machines has a ceiling
<!-- bite: 0e21718d-7c0b-42fd-8bda-e335caf029e5 -->

Adding machines helps, but only up to a point, and this part shows why.

**Amdahl's law** says, in words: if part of the work can't be split across machines, that part sets a limit on the speed-up, however many machines you add. With $s$ for the share of work that can't be split and $n$ machines:

$$\text{speed-up}(n) = \frac{1}{s + \frac{1 - s}{n}}$$

If 5% can't be split, 8 machines give 5.9 times the speed, and no number of machines gives more than $1/s = 20$.

## 6. Vertical versus horizontal scaling: the universal scalability law
<!-- bite: d6de39b7-3f03-40da-b5e4-9b2cbbe797a1 -->

A second law shows that past a point, more machines make things worse.

**The universal scalability law** adds what Amdahl leaves out. Machines also wait for each other (**contention**, $\alpha$) and must keep each other in step (**coherence**, $\beta$). Coherence grows with every *pair* of machines, so past a certain point adding machines lowers capacity:

$$C(n) = \frac{n}{1 + \alpha(n - 1) + \beta n(n - 1)}$$

With 5% contention and 0.1% coherence cost, capacity peaks at about $\sqrt{(1 - \alpha)/\beta} \approx 31$ machines, at 9 times one machine. At 60 machines it's back down to 8 times, and at 100 machines 6.3 times. The numbers are illustrative; in practice $\alpha$ and $\beta$ are fitted from load-test measurements. The lesson is real, though: the fix for a contended lock or a chatty protocol is to remove it, not to add machines.

## 6. Vertical versus horizontal scaling: the scaling toolkit
<!-- bite: 7dc38223-bcdc-4077-9900-74845fcdc1d9 -->

This is a short list of the usual ways to grow a system, each with its own lesson.

When one server isn't enough, these are the standard moves, each with its own lesson:

1. **Add a [[architecture/02-building-blocks/01-load-balancing-and-proxies/index|load balancer]]** and more stateless app servers, to scale compute horizontally.
2. **[[architecture/02-building-blocks/02-caching/index|Cache]]** hot data to take reads off the database, which is usually the first bottleneck.
3. **[[architecture/02-building-blocks/03-databases-at-scale|Scale the database]]**: read replicas for read-heavy load, sharding for write-heavy load.
4. **[[architecture/02-building-blocks/04-messaging-and-async/index|Go asynchronous]]**: move slow work to a queue so requests return quickly.
5. **Use a [[architecture/02-building-blocks/01-load-balancing-and-proxies/index|CDN]]** to serve static content from near users.

## Seeing the scaling ceiling
<!-- bite: ac5803e2-b02c-4e4c-b7a5-0b7b90f5bb36 -->

The grey dashed line is perfect scaling. Amdahl's curve (blue) keeps rising but never passes 20. The universal scalability law (orange) peaks at 9 times near 31 machines, then falls as machines spend more time keeping each other in step.

![Speed-up against number of machines: the Amdahl curve with 5 percent that cannot be split rises towards 20; the USL curve with 5 percent contention and 0.1 percent coherence peaks at 9 times at 31 machines and falls to 6.3 at 100.](../../images/sd-scaling-ceiling.svg)

## 7. Runnable example: the numbers behind this lesson
<!-- bite: e370e5ce-9cfa-4a4b-89ab-6f190da695d5 -->

`scaling.ts` has percentiles, the queueing formula, a request-by-request server simulation with a seeded random generator (so every run sees the same traffic), the bottleneck rule, and both scaling laws. `scaling.test.ts` checks every number used above.

```ts
// scaling.ts — the arithmetic behind performance and scalability: percentiles, how waiting grows as a server
// fills up, the bottleneck that sets a system's throughput, and why adding machines stops helping.
// These are models: each function says what it assumes.

/** The value at or below which p% of samples fall (the nearest-rank method). p99 of 1,000 samples is the 990th smallest. */
export function percentile(samples: readonly number[], p: number): number {
  if (samples.length === 0) throw new RangeError("no samples");
  const sorted = [...samples].sort((a, b) => a - b);
  const rank = Math.max(1, Math.ceil((p / 100) * sorted.length));
  return sorted[rank - 1];
}

export function mean(samples: readonly number[]): number {
  return samples.reduce((sum, x) => sum + x, 0) / samples.length;
}

/** A small seeded random number generator (mulberry32), so every run sees the same "random" traffic. */
export function seeded(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** An exponentially distributed wait with the given mean: how long until the next random event. */
function exponential(random: () => number, mean: number): number {
  return -mean * Math.log(1 - random());
}

/**
 * Average time a request spends in a single server, waiting plus being served, when requests arrive at random
 * and service times vary at random (the M/M/1 queueing model): service time ÷ (1 − utilisation).
 * Utilisation is the fraction of time the server is busy: arrival rate × service time.
 */
export function responseTime(serviceMs: number, utilisation: number): number {
  return utilisation >= 1 ? Infinity : serviceMs / (1 - utilisation);
}

/** The same server, simulated request by request, to check the formula and to see the tail it doesn't show. */
export function simulateServer(serviceMs: number, utilisation: number, requests: number, seed: number) {
  const random = seeded(seed);
  const gapMs = serviceMs / utilisation; // average time between arrivals
  let arrives = 0;
  let free = 0; // when the server finishes its current request
  const times: number[] = [];
  for (let i = 0; i < requests; i++) {
    arrives += exponential(random, gapMs);
    const starts = Math.max(arrives, free); // wait if the server is busy
    free = starts + exponential(random, serviceMs);
    times.push(free - arrives);
  }
  return { mean: mean(times), p50: percentile(times, 50), p99: percentile(times, 99) };
}

export interface Stage {
  name: string;
  perSecond: number; // the most requests this stage can handle a second
}

/** A request passes through every stage, so the system handles only as many as its slowest stage. */
export function throughput(stages: readonly Stage[]): { perSecond: number; bottleneck: string } {
  const slowest = stages.reduce((a, b) => (b.perSecond < a.perSecond ? b : a));
  return { perSecond: slowest.perSecond, bottleneck: slowest.name };
}

/** Amdahl's law: n machines speed up the part that can be split, not the part that can't (`serial`, 0 to 1). */
export function amdahl(n: number, serial: number): number {
  return 1 / (serial + (1 - serial) / n);
}

/**
 * The universal scalability law: capacity of n machines relative to one, when they also wait for each other
 * (contention, alpha) and must keep each other in step (coherence, beta). Past a point, adding machines lowers it.
 */
export function usl(n: number, alpha: number, beta: number): number {
  return n / (1 + alpha * (n - 1) + beta * n * (n - 1));
}

/** Where the universal scalability law peaks: the number of machines that gives the most capacity. */
export function uslPeak(alpha: number, beta: number): number {
  return Math.sqrt((1 - alpha) / beta);
}
```

## 7. Runnable example: the tests
<!-- bite: fd042893-20cf-4fae-9183-26b66b736390 -->

This file checks every number in the lesson against the code.

```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { amdahl, mean, percentile, responseTime, seeded, simulateServer, throughput, usl, uslPeak } from "./scaling.ts";

test("percentiles, by the nearest-rank method", () => {
  const tens = [10, 1, 9, 2, 8, 3, 7, 4, 6, 5]; // order doesn't matter
  assert.deepEqual([50, 90, 99, 100].map((p) => percentile(tens, p)), [5, 9, 10, 10]);
  assert.throws(() => percentile([], 50), RangeError);
});

test("an average hides the slow requests that p99 shows", () => {
  const random = seeded(42);
  const latencies: number[] = [];
  for (let i = 0; i < 1_000; i++) {
    const slow = random() < 0.02; // 2% of requests hit something slow: a cold cache, a lock, a retry
    latencies.push(slow ? 1_500 + 1_000 * random() : 40 + 20 * random());
  }
  const [avg, p50, p95, p99] = [mean(latencies), ...[50, 95, 99].map((p) => percentile(latencies, p))].map(Math.round);
  assert.deepEqual({ avg, p50, p95, p99 }, { avg: 93, p50: 50, p95: 59, p99: 2_208 });
  // The average describes nobody: 98% of requests take 40–60 ms, and 1 in 100 takes over 2 seconds.
});

test("waiting grows slowly, then all at once, as a server fills up", () => {
  const ms = [0.5, 0.8, 0.9, 0.95, 0.99].map((busy) => Math.round(responseTime(10, busy)));
  assert.deepEqual(ms, [20, 50, 100, 200, 1_000]); // 10 ms of work; the rest is queueing
  assert.equal(responseTime(10, 1), Infinity); // at 100% the queue grows without limit
});

test("the simulated server agrees with the formula, and shows the tail it hides", () => {
  for (const busy of [0.5, 0.8, 0.9]) {
    const sim = simulateServer(10, busy, 200_000, 7);
    const model = responseTime(10, busy);
    assert.ok(Math.abs(sim.mean - model) / model < 0.1, `${busy}: simulated ${sim.mean}, model ${model}`);
    // In this model, p99 is about ln(100) ≈ 4.6 times the mean: at 90% busy, a 10 ms job has a p99 near half a second.
    assert.ok(Math.abs(sim.p99 / sim.mean - Math.log(100)) < 0.5, `${busy}: p99 ${sim.p99}, mean ${sim.mean}`);
  }
});

test("performance problem or scalability problem? Look at it under light load", () => {
  const slowCode = responseTime(300, 0.1); // 300 ms of work, almost idle
  const busyServer = responseTime(10, 0.95); // 10 ms of work, nearly full
  assert.equal(Math.round(slowCode), 333); // slow even when idle: a performance problem; more servers won't help
  assert.equal(Math.round(busyServer), 200); // fast when idle, slow when busy: a scalability problem
  assert.equal(Math.round(responseTime(10, 0.95 / 2)), 19); // a second server halves the load: fixed
  assert.equal(Math.round(responseTime(300, 0.1 / 2)), 316); // a second server barely helps the slow code
});

test("a system handles only as many requests as its slowest stage", () => {
  const stages = [
    { name: "load balancer", perSecond: 50_000 },
    { name: "app servers", perSecond: 4 * 800 },
    { name: "database writes", perSecond: 2_000 },
  ];
  assert.deepEqual(throughput(stages), { perSecond: 2_000, bottleneck: "database writes" });
  stages[1].perSecond = 8 * 800; // four more app servers...
  assert.deepEqual(throughput(stages), { perSecond: 2_000, bottleneck: "database writes" }); // ...change nothing
});

test("why adding machines stops helping, and can make things worse", () => {
  // Amdahl: if 5% of the work can't be split, 8 machines give under 6 times the speed, and no number gives more than 20.
  assert.equal(amdahl(8, 0.05).toFixed(2), "5.93");
  assert.ok(amdahl(1_000_000, 0.05) < 20);
  // The universal scalability law, with 5% contention and 0.1% coherence cost: capacity peaks near 31 machines.
  assert.equal(Math.round(uslPeak(0.05, 0.001)), 31);
  assert.deepEqual([8, 31, 60, 100].map((n) => usl(n, 0.05, 0.001).toFixed(1)), ["5.7", "9.0", "8.0", "6.3"]);
});
```

**Lab:** the code is in [`architecture/01-system-design-fundamentals/02-scalability-and-performance/labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/architecture/01-system-design-fundamentals/02-scalability-and-performance/labs/typescript). From the vault root, `python3 labs/run.py scalability-and-performance/typescript` runs the tests and checks this page still shows the same code. Inside the folder, `node --test` runs the tests alone. Expect seven passing tests; the simulation takes under a second.

## Common pitfalls
<!-- bite: c3067dca-6c59-46af-96ea-a4925fae8143 -->

1. **Using the average.** It hides the tail. Report p50, p95 and p99.
2. **Adding servers to a performance problem.** If it's slow when idle, more servers won't help.
3. **Running servers near 100%.** Waiting grows without limit as utilisation nears full. Leave headroom.
4. **Scaling the wrong stage.** More app servers do nothing when the database is the bottleneck. Find the slowest stage first.
5. **Scaling out with state on the servers.** Sessions or baskets in server memory break as soon as a second server is added.
6. **Assuming more machines always help.** Contention and coherence costs set a ceiling, and past it capacity falls.
7. **Guessing the bottleneck.** You scale what the [[devops/07-observability/index|measurements]] say is the constraint, not what you assume. In the [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|record-generator pipeline]], the bottleneck was the database write path, not the file reading. You have to measure to know.

## Check your understanding
<!-- bite: 0e8c7fed-693c-49de-aa75-d17d6506b183 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cfaf5e31" -->
   An endpoint takes 800 ms with one user and 850 ms with a thousand users. What kind of problem is this?

   - [x] A performance problem: it is slow even with one user, so look at what each request does first
   - [ ] A scalability problem: add more servers
   - [ ] Both, equally
   - [ ] Neither: 850 ms is fine

   <details><summary>Answer</summary>

   It's slow even under light load, and load barely changes it, so it's a performance problem. Look for a slow query, a missing index or an external call before adding servers.

   </details>

2. <!-- q: open id="52722d0f" -->
   Why is the average a poor summary of latency? Give an example where it misleads.

   <details><summary>Answer</summary>

   A few very slow requests pull the average up while most requests are much faster, so it describes no real request and also hides how bad the slow ones are. For example, if 98% of requests take about 50 ms and 2% take about 2 seconds, the average is about 93 ms: nearly double the typical request, yet far below what the unlucky 1 in 100 sees.

   </details>

3. <!-- q: gap id="3ac44218" answers="75|0.75|75%;100" -->
   Fill in the gaps. A server handles requests that each need 25 ms of work, and 30 arrive a second at random. Its utilisation is ___ percent, and by the formula T = S ÷ (1 − utilisation), its average response time is ___ ms.

   <details><summary>Answer</summary>

   30 × 0.025 s = 0.75, so 75% busy. T = 25 ÷ (1 − 0.75) = 100 ms, four times the work itself. The rest is queueing.

   </details>

4. <!-- q: mcq id="46fe8386" -->
   Why do teams run servers at 50–70% busy at peak instead of 95%?

   - [ ] To save electricity
   - [x] Waiting grows steeply near full, so headroom keeps queues short and absorbs spikes
   - [ ] Servers break if they run above 70%
   - [ ] Load balancers can't send more than 70% of traffic to one server

   <details><summary>Answer</summary>

   Average time is work ÷ (1 − utilisation). At 95% busy that's 20 times the work time, and the tail is worse, so a small spike sends latency through the roof.

   </details>

5. <!-- q: exact id="489f11e5" answer="25" -->
   Amdahl's law says the part of a job that can't be split across machines limits the speed-up. If 4% of a job can't be split, what is the most any number of machines can speed it up?

   <details><summary>Answer</summary>

   25 times. The speed-up can never exceed 1 ÷ 0.04 = 25, because the part that can't be split always takes 4% of the original time.

   </details>

6. <!-- q: mcq id="a5475760" -->
   A checkout service keeps each customer's basket in its own server's memory. What must change before you can add a second server behind a load balancer?

   - [ ] Nothing, the load balancer copies the memory
   - [x] Move the basket to a shared store, so the servers become stateless and any server can handle any request
   - [ ] Make the servers bigger first
   - [ ] Run both servers at 100%

   <details><summary>Answer</summary>

   A customer's next request might land on the other server, which doesn't have the basket. Moving state to a shared database or cache makes the servers stateless, which is what horizontal scaling needs.

   </details>

## Check your understanding: worked problems
<!-- bite: 3683bfa9-8051-40df-9dfb-c4a8d0010804 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="0b353ec5" answers="55;120;300" -->
   Fill in the gaps. Ten requests took these times, in milliseconds: 120, 45, 60, 52, 300, 48, 55, 70, 50, 65. By the nearest-rank method (sort, then take the value at position ⌈p/100 × n⌉), p50 is ___ ms, p90 is ___ ms and p99 is ___ ms.

   <details><summary>Answer</summary>

   Sorted: 45, 48, 50, 52, 55, 60, 65, 70, 120, 300. p50 is position 5, which is 55. p90 is position 9, which is 120. p99 is position ⌈9.9⌉ = 10, which is 300. (The average, 86.5 ms, matches none of them.)

   </details>

2. <!-- q: exact id="af3fd775" answer="2500" accept="2,500" -->
   A request passes through four stages, each with the most it can handle a second:

   | Stage | Capacity a second |
   |---|---|
   | load balancer | 30,000 |
   | app servers | 6 servers × 700 each |
   | cache | 12,000 |
   | database writes | 2,500 |

   How many requests a second can the whole system handle?

   <details><summary>Answer</summary>

   2,500, limited by the database writes. The app servers give 4,200 and everything else more, but every request passes through the slowest stage.

   </details>

3. <!-- q: exact id="c78e7891" answer="5.26315789474" sigfigs="2" -->
   Amdahl's law: speed-up(n) = 1 ÷ (s + (1 − s) ÷ n), where s is the share of work that can't be split. If s = 0.1, what speed-up do 10 machines give?

   <details><summary>Answer</summary>

   About 5.3. 1 ÷ (0.1 + 0.9 ÷ 10) = 1 ÷ 0.19 ≈ 5.26, barely half of the 10 you might hope for.

   </details>

4. <!-- q: exact id="fb8d73dd" answer="39.4993932862" sigfigs="2" accept="0.39|0.395" -->
   A page makes 50 independent calls to a service. Each call has a 1% chance of being slower than the service's p99. What is the chance, as a percentage, that at least one of the 50 calls is slower than p99? Use 1 − 0.99^50.

   <details><summary>Answer</summary>

   About 39%. 0.99^50 ≈ 0.605 is the chance that all 50 are fast, so 1 − 0.605 ≈ 0.395. That's why tail latency matters more than it looks.

   </details>

5. <!-- q: sketch id="87afbb99" -->
   Draw the request paths of a ticket shop on paper, writing each stage's capacity in its box, and circle the bottleneck for orders. Images go from users to a CDN that handles 80,000 requests a second. Orders go from users to a load balancer (40,000 a second), then to 6 app servers that handle 500 a second each. The app servers read from a cache (25,000 reads a second), and every order writes once to the database (1,200 writes a second).

   <details><summary>Answer</summary>

   ![Answer sketch: users fetch images from a CDN (80,000 a second) and send orders through a load balancer (40,000) to six app servers (3,000 in total); the servers read a cache (25,000) and every order writes to the database (1,200), circled in red as the bottleneck.](../../images/sd-sketch-bottleneck.svg)

   What to check:
   - Images and orders are two separate paths; the CDN never touches the app servers.
   - The app servers' box says 3,000 a second (6 × 500), not 500.
   - The database is circled: every order writes to it, so orders top out at 1,200 a second.
   - Adding app servers would not help until the database is fixed.

   </details>

## Practice — independent task
<!-- bite: bd76ab3c-c18a-4b60-9495-857d22a71ec8 -->

**Measure your own service under load, and name its problem.**

1. Pick an endpoint on your flagship, or any service you run locally.
2. With a load tool such as `autocannon` or `k6`, measure p50, p95 and p99 at three load levels: light (a few requests a second), medium, and a level where latency clearly rises. Keep the tool and the service on the same machine, and write the machine and settings down.
3. Decide: performance problem, scalability problem, both, or neither. Use the light-load latency to decide.
4. Work out the utilisation of the stage you think is the bottleneck at your highest load, and compare the formula's predicted average with what you measured.

## Practice — independent task: a smaller step, and when you're done
<!-- bite: bf4ca3fe-2b99-4ade-83bf-ef75e3b038fe -->

Here is a smaller step to start with, and how to know you've finished.

**A smaller step first:** in the lab, change the slow share from 2% to 5%. Predict p95 and p99 before running, then check.

**Done when:** you have a table of p50, p95 and p99 at three loads with the environment written down, a diagnosis that cites the light-load number, the bottleneck named with your evidence, and one sentence on how far the formula's prediction was from your measurement and why.

## Tradeoffs, limits and extensions
<!-- bite: 81899a0a-d241-4c70-8cce-f2a5530210a2 -->

- **The queueing formula is a model.** It assumes one server and random arrivals and work times. Real servers have several workers, connection pools and garbage-collection pauses. Use it to predict the shape and to sanity-check measurements, not as a capacity plan.
- **Percentiles don't average.** The p99 of two servers isn't the average of their p99s. Combine the raw measurements, or histograms, and compute the percentile from those.
- **Latency targets usually include the network.** What users see adds round trips that server-side measurements miss; [[networking/15-network-performance|network performance]] covers that part.
- **The scaling laws need measurements.** Fit $\alpha$ and $\beta$ from load tests at several machine counts before believing a predicted peak.

## Before moving on
<!-- bite: cf57f5f3-5d0e-4975-a3aa-c577d59945d3 -->

You can tell a performance problem from a scalability problem, read a latency distribution by its percentiles, predict how utilisation drives waiting, find the bottleneck, and explain why scaling out has a ceiling.

**Recap.** Performance is speed for one request; scalability is keeping that speed as load grows. Compare latency at light and heavy load to tell them apart. Latency is a distribution: report p50, p95 and p99, never only the average. Waiting grows as work ÷ (1 − utilisation), slowly and then suddenly, so leave headroom. A system's throughput is its slowest stage's, so find that stage before scaling. Start vertical, scale out with stateless servers, and remember that work which can't be split, contention and coherence put a ceiling on adding machines. Scaling is finding the current bottleneck and relieving it, again and again, guided by measurements.

**Next.** [[architecture/02-building-blocks/02-caching/index|Caching]] and [[architecture/02-building-blocks/01-load-balancing-and-proxies/index|load balancing]] in week 2: the first two moves in the scaling toolkit, and where they put new bottlenecks.

## Related
<!-- bite: a0da63d4-fc9e-4c2b-abb8-4ec7a563279d -->
- [[architecture/01-system-design-fundamentals/01-how-to-approach-system-design/index|How to approach system design]] — where finding bottlenecks fits in a design
- [[architecture/01-system-design-fundamentals/03-availability-and-reliability|Availability & Reliability]] — horizontal scaling also buys fault tolerance
- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience patterns]] — Little's law, and what to do when a dependency is the bottleneck
- [[architecture/02-building-blocks/index|Building Blocks]] — the tools in the scaling toolkit
- [[machine-learning/index|ML Engineer]]'s data pipelines — throughput and latency in another domain

## About this lesson
<!-- bite: e412fb35-dbaf-4c49-9cb7-7d3e0c2802b9 -->

**Level:** Intermediate. **Covers:** From the roadmap.sh system-design roadmap. The vocabulary that's constantly confused, made precise: performance and scalability, latency and throughput, averages and percentiles, scaling up and scaling out. It also covers the arithmetic underneath: why a server's response time explodes as it nears full, why a system is only as fast as its slowest stage, and why adding machines eventually stops helping. The worked example follows a checkout service through a sale, from "it's slow" to a diagnosis and a fix. The lab checks every number.
