---
id: 3b58cbb8-b8bf-4dd0-a5d4-9e15834ea17b
---

# Load Testing 1: Smoke, Average Load and How to Measure

**Load testing sends a backend many requests at once, the way real customers would, to see how fast it answers and when it stops coping; it only tells the truth if requests arrive at a set rate like a real crowd, and if you read percentiles, not the average.**

## What load testing is
<!-- bite: 2963efa2-5e2a-441a-be48-29dc2f017608 -->

Ordinary tests send one request at a time and check the answer. Some failures only appear when many people use the app at once: a queue that builds, a pool that runs dry, a lock everyone waits on. A ticket site is fine all year and falls over the morning a big concert goes on sale. **Load testing** finds those failures on purpose, before the crowd does.

A load test has three parts: a **load generator** that sends requests, a **load profile** (how many, how fast, for how long), and the measurements: throughput, error rate and latency percentiles. This lesson writes a small load generator, runs the two gentlest profiles, a smoke test and an average-load test, and then shows the mistake that makes most first load tests lie.

## Before you start
<!-- bite: 7db82346-b192-40eb-be37-d741157253dc -->

You should have finished [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend 1]], and read percentiles in [[backend/14-production-engineering/02-observability-2/index|Observability 2]].

After this lesson you will be able to:

1. Name the six kinds of load test and what each answers.
2. Run a smoke test and an average-load test, and read their results.
3. Explain the open and closed load models, and why a closed one hides queues.
4. Write the same test in k6, the tool most teams use.

## Where we stopped
<!-- bite: e15ad32e-8805-4ee7-85b0-ee4c07e447fa -->

The tests so far send one request at a time. Today `load.ts` adds an open-model and a closed-model load generator and a `summary` of the results, and `server.ts` is Mama Put's menu as one process doing 20 ms of work a request, so it can answer at most 50 a second.

## Think of it like this
<!-- bite: c8bab508-c41a-4245-a37d-6cb2ffe20a06 -->

Mama Put wants to know if her kitchen can handle Friday lunch. She doesn't wait for Friday. On Tuesday she asks her cousins to come in, one every few seconds, and order.

First, one cousin, to check the kitchen works at all. Then a normal lunchtime's worth. Then she makes the mistake: she sends four cousins and tells each one to order again as soon as their food comes. The kitchen is never swamped, because a cousin waiting for food isn't ordering. Real Friday customers don't wait for each other; they just keep arriving.

**Where the picture stops working.** Cousins are polite. Real crowds also retry, refresh and give up, which the next lessons add.

## Six kinds of load test
<!-- bite: 19661ea9-31fd-465c-bd79-18fc5aa688ca -->

1. **Smoke**: a trickle of requests for a minute. Does the system work at all under the test setup? Run it before every bigger test.
2. **Average load**: a normal day's traffic, for long enough to settle. Does it meet its targets (the SLO from [[backend/14-production-engineering/04-slos-and-slis/index|SLOs and SLIs]]) on an ordinary day?
3. **Stress**: more than normal, stepping up. How does it behave above normal, and what fails first?
4. **Spike**: a sudden jump, such as ten times normal at once. Does it survive the jump and recover afterwards?
5. **Soak**: normal load for hours. Do leaks, growing queues or filling disks appear over time?
6. **Breakpoint**: keep increasing until it fails. Where's the limit?

This lesson does the first two; [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] does stress, spike and breakpoint, and [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]] the soak.

## Terms used in this lesson
<!-- bite: 8ad5d36f-531d-481b-8185-4d4607240bf0 -->

1. **Load generator**: This is the program that sends the test's requests, such as k6 or this lesson's `load.ts`.
2. **Throughput**: This is how many requests are answered per second.
3. **Open model**: This is requests arriving at a set rate, regardless of how fast earlier ones are answered, as real customers do.
4. **Closed model**: This is a fixed number of virtual users, each sending a request only after the previous one is answered.
5. **Coordinated omission**: This is a load test leaving out the waiting it caused, because slow answers made it send fewer requests.

## Step 1: a load generator
<!-- bite: 549b9236-da6d-4570-9e8b-27cbc38da244 -->

Create `load.ts`:

```ts
import { request } from "node:http";

export type Result = { ok: boolean; ms: number };

function get(url: string) {
  return new Promise<boolean>((ok) => {
    request(url, { agent: false, timeout: 30_000 }, (r) => { r.resume(); r.on("end", () => ok(r.statusCode === 200)); })
      .on("error", () => ok(false)).end();
  });
}

// Open model: requests arrive at a fixed rate, whether or not earlier ones have been answered, the way
// customers do. Each request's time counts from when it was due to be sent, so time spent waiting in a queue
// is counted too.
export async function openLoad(url: string, perSecond: number, seconds: number): Promise<Result[]> {
  const start = performance.now(), n = Math.round(perSecond * seconds), gap = 1000 / perSecond;
  return Promise.all(Array.from({ length: n }, async (_, i) => {
    const due = start + i * gap;
    await new Promise((z) => setTimeout(z, Math.max(0, due - performance.now())));
    const ok = await get(url);
    return { ok, ms: performance.now() - due };
  }));
}

// Closed model: a fixed number of users, each sending a request only after the last one was answered.
// A slow server makes the users send less, so they never see the queue a real crowd would build.
export async function closedLoad(url: string, users: number, seconds: number): Promise<Result[]> {
  const end = performance.now() + seconds * 1000, out: Result[] = [];
  await Promise.all(Array.from({ length: users }, async () => {
    while (performance.now() < end) {
      const t = performance.now();
      const ok = await get(url);
      out.push({ ok, ms: performance.now() - t });
    }
  }));
  return out;
}

// The numbers a load test reports.
export function summary(rs: Result[], seconds: number) {
  const ms = rs.map((r) => r.ms).sort((a, b) => a - b);
  const p = (q: number) => ms[Math.min(ms.length - 1, Math.floor(q * ms.length))];
  return { requests: rs.length, perSecond: rs.length / seconds, errors: rs.filter((r) => !r.ok).length / rs.length,
           p50: p(0.5), p95: p(0.95), p99: p(0.99), mean: ms.reduce((a, b) => a + b, 0) / ms.length };
}
```

1. **`openLoad`** schedules each request at its time and measures from when it was *due*, so a request that waited in a queue on the server, or behind the generator, counts that wait.
2. **`closedLoad`** runs a fixed number of users, each waiting for its answer before sending the next.
3. **`summary`** reports throughput, the error rate and the p50, p95 and p99.

**Done when** `load.ts` exists.

## Step 2: a smoke test
<!-- bite: d36c859c-5dd6-459d-a340-a7fb4a1ab9ff -->

Start the server and send 1 request a second for 5 seconds.

<details><summary>What you should see</summary>

5 requests, no errors, p99 about 20 ms, the server's own work. Boring, which is the point: if a smoke test fails, the bigger tests would only measure a broken setup (wrong URL, an expired test token, a missing route), and you'd waste an afternoon reading their numbers.

</details>

**Done when** the smoke test passed with no errors.

## Step 3: an average load
<!-- bite: 9dfc91d9-5190-4272-bc77-141ad5ba7674 -->

Send 30 a second for 10 seconds, 60% of what one process can do.

<details><summary>What you should see</summary>

About 300 requests, no errors, a p50 near 20 ms and a p99 under 100: sometimes two requests arrive close together and one waits for the other. This is the test that should be checked against your SLO on every release; a release that makes the average-load p99 jump is a release to stop.

</details>

**Done when** the p99 stayed low at 30 a second.

## Step 4: overload, measured two ways
<!-- bite: f8da8872-abf2-4e60-8c3c-c1b5ccdb11f1 -->

The server can do 50 a second. Load it with 4 closed-model users for 8 seconds, then with an open-model crowd arriving at 80 a second.

<details><summary>What you should see</summary>

Closed, 4 users: about 50 requests a second, a p99 of about 80 ms. It looks fine. Open, 80 a second: a p99 of several seconds, rising for as long as the test runs, because 80 arrive and 50 leave every second, so the queue grows by 30 a second. The closed test hid it: as the server slowed, its 4 users sent less, and the waiting they'd have done never got measured. That's coordinated omission, and a load test that has it can say "fine" while real customers time out.

</details>

![The same overloaded server measured two ways: 4 closed-model users report a p99 of about 80 ms; an open-model crowd at 80 a second sees the queue grow and a p99 of several seconds](../../images/bt-open-closed.svg)

Real customers are an open model: they arrive whether or not your server is coping. Use arrival-rate load (k6's `constant-arrival-rate` and `ramping-arrival-rate`), and read percentiles, never the mean.

**Done when** the open model's p99 was more than five times the closed one's.

## Step 5: the same in k6
<!-- bite: c87b1480-a113-4b3c-9c0f-6af226eafdd2 -->

Most teams use **k6**: tests are JavaScript, it reports percentiles, and it fails the run when a threshold is missed, which makes it a pipeline step like [[backend/13-cloud-and-infrastructure/06-ci-cd-1/index|CI/CD 1]]'s. This lesson's average-load test, as a k6 script:

```javascript
import http from "k6/http";
import { check } from "k6";

export const options = {
  scenarios: {
    average: { executor: "constant-arrival-rate", rate: 30, timeUnit: "1s", duration: "10m",
               preAllocatedVUs: 20, maxVUs: 100 },   // an open model: 30 arrivals a second
  },
  thresholds: {
    http_req_duration: ["p(95)<200", "p(99)<400"],   // the run fails if these are missed
    http_req_failed: ["rate<0.01"],
  },
};

export default function () {
  const res = http.get("https://staging.mamaput.example/menu");
  check(res, { "status is 200": (r) => r.status === 200 });
}
```

Run load tests against a staging copy that's shaped like production, never against production without everyone knowing, and from a machine that isn't itself the bottleneck: if the generator's CPU is at 100%, you're measuring the generator.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py load-and-performance-testing/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node, and takes about 40 seconds.

**Done when** you can point at the line that makes the k6 test open-model.

## Step 6: your turn
<!-- bite: 2692fe73-98d8-441b-8c2c-f80823d64622 -->

On your own, without the lab: Mama Put's lunch peak is 120 orders a minute, and an order is 1 menu load, 1 cart update and 1 order placement. Turn that into an average-load test: the arrival rate for each endpoint, the duration, and the thresholds, and say which tool you'd use (k6, Artillery, Gatling or Locust) and why.

<details><summary>What you should see</summary>

120 orders a minute is 2 a second, so 2 a second each to `/menu`, `/cart` and `/orders`, or a k6 scenario where each arrival does all three in order with short pauses between, which is closer to real behaviour. Run it 15 to 30 minutes, long enough for caches and pools to settle. Thresholds from the SLO: p99 under 1 second for `/orders` and fewer than 0.1% errors, with tags per endpoint so each has its own. k6 suits a team writing JavaScript and wanting results in CI; Artillery is similar with YAML; Gatling (Scala or Java) and Locust (Python) fit teams in those languages. Pick the one your team will actually maintain.

</details>

**Done when** you have rates, a duration and thresholds.

## Check your understanding
<!-- bite: b22394a9-1f96-486a-8f40-93a14e6ab0f8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="24958727" -->
   Why run a smoke test before a big load test?

   - [ ] to warm the cache
   - [x] to check the test setup works at all, so the big test doesn't measure a broken URL or token
   - [ ] to find the breakpoint
   - [ ] it's required by k6

   <details><summary>Answer</summary>

   A big test against a broken setup produces impressive numbers about nothing.

   </details>

2. <!-- q: exact id="ac4579d7" answer="30" -->
   A server answers at most 50 requests a second, and requests arrive at 80 a second. By how many does its queue grow each second?

   <details><summary>Answer</summary>

   80 in, 50 out: 30 more waiting every second, for as long as the arrival rate stays above capacity.

   </details>

3. <!-- q: mcq id="177bec0f" -->
   Four closed-model users report a p99 of 80 ms against an overloaded server. Why is that misleading?

   - [ ] 4 users is too few to measure
   - [x] each user waits for its answer before sending again, so a slow server makes them send less, and the queue real customers would build never forms
   - [ ] closed models don't measure the p99
   - [ ] the server was warming up

   <details><summary>Answer</summary>

   That's coordinated omission: the test slows down with the server and leaves out the waiting. Use an open model (arrival rate).

   </details>

4. <!-- q: mcq id="cbded726" -->
   Which test answers "will we survive a normal Friday lunch?"

   - [ ] smoke
   - [x] average load
   - [ ] breakpoint
   - [ ] soak

   <details><summary>Answer</summary>

   Average load at a normal peak's rate, checked against the SLO. The others answer different questions.

   </details>

5. <!-- q: open id="f504d0fc" -->
   A teammate's load test runs 100 virtual users, each requesting `/menu` in a loop as fast as possible, and reports "p95 = 120 ms, all good". Production slows to seconds every lunchtime with about 300 requests a second. Explain why the test didn't find it, and how you'd change it.

   <details><summary>Answer</summary>

   It's a closed model: 100 users each waiting for an answer before the next request, so the request rate is whatever the server can manage, and the test can never push it past capacity or see the queue that forms when arrivals outpace it. "As fast as possible" also isn't how customers behave. Change it to an open model at production's real rate and above it (k6's `constant-arrival-rate` at 300 a second, then a stress test stepping to 400 and 500), with enough virtual users allowed that the generator never runs out of them, measured from each request's scheduled time, and with thresholds on p95 and p99 so the run fails when they're missed. Then look at which resource runs out first.

   </details>

## Before moving on
<!-- bite: 14dd5fe1-ebd6-40dd-a3dd-1a294d02de5d -->

The menu holds at a normal load. [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]] goes back to single requests for the cases ordinary tests miss: time, auth and flakiness. Then [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] pushes past normal: stress, a sudden spike, and the breakpoint.

## Related
<!-- bite: 34e72b93-4f2c-410b-85a6-8231bc0c9dea -->

- [[backend/14-production-engineering/02-observability-2/index|Observability 2]]: percentiles and why the mean misleads.
- [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]]: the capacity of one process.
- [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]]: stress, spike and breakpoint.

## Seen in the wild
<!-- bite: 361ccb88-182c-42ca-871c-1e03c6265f01 -->

- NextVibe: backend load testing of NestJS, Prisma and Socket.IO.
- NextVibe: frontend testing of Redux, RTK Query and component validation.

## About this lesson
<!-- bite: ce3a38a8-9b85-4f8e-8957-c231872f7f5b -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 3 on load testing, backend section 15. Rewritten 2026-11-30 from the earlier single "Load and Performance Testing" lesson; its token-pooling and rate-limit sections moved to parts 3 and 2.
- **Checked (once run):** the lab runs the menu server (20 ms of CPU a request) as a child process and asserts: a smoke test at 1 a second for 5 seconds has no errors and a p99 under 60 ms; 30 a second for 10 seconds has no errors and a p99 under 150 ms; at overload, 4 closed-model users see a p99 under 200 ms at no more than 55 a second, and an open model at 80 a second sees a p99 more than five times that. "About 80 ms" and "several seconds" are worked out, not measured. Step 6 is the learner's own and isn't in the lab.
