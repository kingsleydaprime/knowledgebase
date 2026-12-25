---
id: 33d05c39-c395-4331-a356-b5280b16ea1c
---

# Load Testing 2: Stress, Spikes and the Breakpoint

**Past its capacity, a server doesn't slow down gently: requests arrive faster than they leave, the queue grows every second, and latency climbs without limit; stress, spike and breakpoint tests find where that starts and how long recovery takes, and load shedding, refusing what can't be done in time, keeps the rest fast.**

## What stress, spike and breakpoint tests are
<!-- bite: d03cb24c-bee8-401e-8544-2627cfb530a3 -->

[[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]] checked Mama Put's menu at a normal load. Real traffic isn't normal all the time: a promotion doubles it, a celebrity's post sends ten times as many people in one minute, and someday growth pushes the ordinary peak past what the servers can do.

A **stress test** raises the load in steps above normal and watches what changes first. A **breakpoint test** keeps raising it until the system misses its target, to find the limit. A **spike test** jumps to many times normal at once and drops back, to see whether the system survives and how long it takes to recover. This lesson runs all three against the menu server, which can do 50 requests a second, and then adds **load shedding**: answering `503` at once when it's already too busy.

## Before you start
<!-- bite: ff6f233d-8ae2-4969-af12-205e65462ad3 -->

You should have finished [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]] and [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]].

After this lesson you will be able to:

1. Run stress, breakpoint and spike tests as stages of arrival rate.
2. Explain why latency climbs without limit past capacity.
3. Measure how long a system takes to recover after a spike.
4. Shed load so the requests you accept stay fast, and say what it costs.

## Where we stopped
<!-- bite: ae0cc296-3734-48cc-981f-0fa96475b205 -->

`load.ts` ran one rate at a time. Today `stages.ts` runs several rates in a row, like k6's `ramping-arrival-rate`, and reports each window's p99 and refusals; `server.ts` is the menu server again, still 50 a second at most, now waiting on a database instead of using the CPU, and with an optional `MAX_IN_FLIGHT` limit.

## Think of it like this
<!-- bite: 023797f8-262a-437a-90a5-f4ecd28ce10f -->

Mama Put's kitchen does 50 plates an hour. At 40 customers an hour, nobody waits long. At 60, ten more arrive each hour than leave, and the line gets longer and longer; by the end of lunch the last customer waits an hour and a half.

One day a bus of 150 people pulls up. Every one joins the line. Long after the bus has gone, the customers who arrive normally are still stuck behind the bus.

So Mama Put tries a new rule: when twenty people are already waiting, the door keeper says "sorry, full, try again in a few minutes". Some bus passengers are turned away. Everyone inside gets fed quickly, and when the bus leaves, the kitchen is back to normal at once.

**Where the picture stops working.** Turned-away customers often come straight back. Retries from clients, as in [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]], can turn a short spike into a long one unless they back off.

## Terms used in this lesson
<!-- bite: dd71e530-c665-4493-8ae7-cffbe07d5fce -->

1. **Capacity**: This is the most requests a second a system can answer within its target.
2. **Stress test**: This is load raised in steps above normal, to see what fails first.
3. **Breakpoint test**: This is load raised until the system misses its target, to find its limit.
4. **Spike test**: This is a sudden jump to many times normal and back, to see whether the system survives and recovers.
5. **Load shedding**: This is refusing requests quickly, with `503` and `Retry-After`, when accepting them would make every request slow.
6. **Recovery time**: This is how long after a spike ends until latency is back to normal.

## Step 1: a server that can shed
<!-- bite: a7c282a9-4d8f-482b-a0f4-980356e1889c -->

Replace `server.ts`:

```ts
import { createServer } from "node:http";

// The menu server from Load Testing 1 (50 a second at most), with two changes. The 20 ms is now a wait for the
// one database connection, not CPU work, so Node stays free to answer the door. And there's one option:
// MAX_IN_FLIGHT, which answers 503 at once when that many requests are already waiting, instead of queueing them.
const limit = Number(process.env.MAX_IN_FLIGHT ?? Infinity);
let inFlight = 0;
let lastQuery = Promise.resolve();
// One connection does one query at a time: each query starts when the one before it ends.
const query = () => (lastQuery = lastQuery.then(() => new Promise<void>((done) => setTimeout(done, 20))));

const server = createServer(async (_, res) => {
  if (inFlight >= limit) { res.statusCode = 503; res.setHeader("retry-after", "1"); res.end(); return; }
  inFlight++;
  await query();
  res.end('{"dishes":42}');
  inFlight--;
});
server.listen(Number(process.argv[2]), "127.0.0.1", () => process.send?.("ready"));
```

`inFlight` counts requests accepted and not yet answered. With `MAX_IN_FLIGHT`, a request arriving when that many are waiting gets `503` straight away, before any work.

Why did the 20 ms change from CPU work to waiting? Because a server can only refuse people if it's free to speak to them. While Node does CPU work, it can't take in new requests: they wait outside, in the operating system's queue, where `inFlight` can't count them. We ran this same spike against the CPU version with the same limit of 20. `inFlight` never went above 1, and nobody was refused. When the work is CPU, the limit has to sit in front of the server, in the load balancer or gateway.

**Done when** `server.ts` has the limit.

## Step 2: load in stages
<!-- bite: 967e3eb8-78c0-42ea-adcc-5055c1a82e54 -->

Create `stages.ts`:

```ts
import { request } from "node:http";

export type Result = { at: number; ok: boolean; status: number; ms: number };

function get(url: string) {
  return new Promise<number>((ok) => {
    request(url, { agent: false, timeout: 30_000 }, (r) => { r.resume(); r.on("end", () => ok(r.statusCode!)); })
      .on("error", () => ok(0)).end();
  });
}

// An open-model load in stages: each stage is a rate held for some seconds, like k6's ramping-arrival-rate.
// Each result records when it was due (seconds from the start), its status, and its time from when it was due.
export async function run(url: string, stages: { perSecond: number; seconds: number }[]) {
  const start = performance.now();
  const due: number[] = [];
  let t = 0;
  for (const s of stages) {
    for (let i = 0; i < s.perSecond * s.seconds; i++) due.push(t + (i * 1000) / s.perSecond);
    t += s.seconds * 1000;
  }
  return Promise.all(due.map(async (d): Promise<Result> => {
    await new Promise((z) => setTimeout(z, Math.max(0, start + d - performance.now())));
    const status = await get(url);
    return { at: d / 1000, ok: status === 200, status, ms: performance.now() - (start + d) };
  }));
}

// p99 of the answered requests, and the share refused or failed, for results due between two times.
export function window(rs: Result[], from: number, to: number) {
  const inside = rs.filter((r) => r.at >= from && r.at < to);
  const ok = inside.filter((r) => r.ok).map((r) => r.ms).sort((a, b) => a - b);
  return { n: inside.length, p99: ok.length ? ok[Math.min(ok.length - 1, Math.floor(0.99 * ok.length))] : NaN,
           failed: inside.filter((r) => !r.ok).length / Math.max(1, inside.length) };
}
```

**Done when** `stages.ts` exists.

## Step 3: stress
<!-- bite: ec1e2718-1e7d-48af-817b-c0cd973ff859 -->

Run 20, 40, 60 and 80 requests a second, 4 seconds each, and read each step's p99.

<details><summary>What you should see</summary>

20 and 40: a p99 of tens of milliseconds. 60: hundreds of milliseconds to over a second, and rising through the step. 80: worse. Below capacity, a queue empties between arrivals; above it, it never does, so each second adds 10 or 30 more waiting requests. There's no gentle slope; there's a cliff at 50, and everything is fine until it isn't.

</details>

![The p99 at each step of the stress test: low at 20 and 40 a second, then climbing steeply at 60 and 80, past the server's capacity of 50](../../images/bt-stress.svg)

**Done when** you've seen the p99 jump past capacity.

## Step 4: the breakpoint
<!-- bite: 4e025fa0-294d-4a00-8ca4-99de1a7fbb22 -->

Ramp from 10 a second up by 5 every second, and find the first second whose p99 passes 200 ms.

<details><summary>What you should see</summary>

Around 50 to 60 a second, close to the server's capacity of 50. That's the number to compare with your real peak: if the breakpoint is 50 and lunch is 40, you have 25% headroom and a reason to add a copy before next month's promotion, as in [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]]. Run the breakpoint test against the whole system, not one process; the first thing to break is often the database's connection limit, not the server.

</details>

**Done when** you have the breakpoint.

## Step 5: a spike, queued and shed
<!-- bite: 0a0b5d07-0c08-422b-92a9-51a9ce69ecf7 -->

Run 10 a second for 3 seconds, then 150 a second for 2 seconds, then 10 a second for 6 seconds: once against the plain server, once with `MAX_IN_FLIGHT=20`.

<details><summary>What you should see</summary>

Queueing: nothing refused, a p99 of several seconds during the spike, and still over a second three to four seconds after it ended. The 200 extra requests have to be worked through at 50 a second, and the normal customers who arrive after the spike wait behind them. Shedding: about 60% refused during the spike, but the ones accepted answered in under half a second, and a second after the spike, the p99 is back to normal. Shedding turns "everyone waits four seconds" into "some get a quick `503`, everyone else is fast", which most customers prefer and which keeps health checks passing.

</details>

![A spike of 150 a second for 2 seconds: the queueing server's p99 stays high for seconds after the spike; the shedding server refuses part of the spike and is back to normal at once](../../images/bt-spike.svg)

Spikes find the other things that break under concurrency too: connection pools that run dry, locks everyone waits on, caches that all expire together ([[backend/09-caching/03-cache-aside-2/index|Cache-Aside 2]]'s stampede), and autoscaling that takes minutes to add copies the spike needed in seconds.

**Done when** the shedding server recovered faster.

## Step 6: rate limits in load tests
<!-- bite: 6166abbd-344c-4a6a-847c-e4f592ce6b64 -->

A load test from one machine looks like one very busy customer, and the rate limits from [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] or the gateway will refuse most of it with `429`. Then the test measures the limiter, not the system. Either give the test its own allowance (a header or an IP range the limiter lets through in staging only), or spread it over many test accounts, as [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]]'s token pool does. And count `429`s separately from errors, so you know which you're looking at.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py load-testing-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node, and takes about a minute.

**Done when** you can say how your load test would get past your own rate limiter.

## Step 7: your turn
<!-- bite: 43286d0f-70d7-42c3-baf3-07b8fed08e90 -->

On your own, without the lab: Mama Put plans a "free jollof at noon" promotion, expected to bring 10 times the normal noon traffic for about 5 minutes. Plan the tests to run beforehand, and the changes you'd make if they fail.

<details><summary>What you should see</summary>

A spike test against staging at 10 times noon traffic for 5 minutes and back, watching p99, errors and recovery time for the whole path (gateway, orders, payments, database), not just one service. A breakpoint test to know the real limit. If it fails: add copies ahead of time, since autoscaling won't react fast enough (schedule the scale-up for 11:45); put the menu behind a cache or CDN, since everyone will load it; shed load at the gateway with a waiting-room or "try again in a minute" page instead of letting orders time out; check the database's connection limit against the number of copies; and make sure clients retry with backoff and jitter. Then run the spike test again.

</details>

**Done when** your plan has a test, a pass mark and a fix for each likely failure.

## Check your understanding
<!-- bite: b0de2d7e-6d78-4146-bde4-a47eab5bbccd -->

Try each one before you open the answer.

1. <!-- q: mcq id="a679e1d0" -->
   A server can answer 50 requests a second. What happens to latency at a steady 55 a second?

   - [ ] it rises 10% and stays there
   - [x] it keeps rising for as long as the rate lasts, because 5 more requests wait every second
   - [ ] nothing: 55 is close to 50
   - [ ] requests start failing at once

   <details><summary>Answer</summary>

   Above capacity, the queue grows without limit. That's why load tests look for the cliff, not a slope.

   </details>

2. <!-- q: exact id="99310b4f" answer="4" -->
   A spike leaves 200 extra requests queued on a server that answers 50 a second. Ignoring new arrivals, how many seconds does it take to work through them?

   <details><summary>Answer</summary>

   200 ÷ 50 = 4 seconds, during which every new request waits behind them.

   </details>

3. <!-- q: mcq id="117cdbe7" -->
   What does load shedding trade?

   - [ ] speed for memory
   - [x] some requests refused quickly for every accepted request staying fast, and faster recovery
   - [ ] correctness for speed
   - [ ] nothing: it's free

   <details><summary>Answer</summary>

   A quick `503` with `Retry-After` is better for the customer than a 10-second wait that times out anyway, and it keeps the server healthy enough to recover.

   </details>

4. <!-- q: mcq id="82de37d6" -->
   A load test from one machine gets mostly `429` responses. What is it measuring?

   - [ ] the system's real capacity
   - [x] the rate limiter, which sees one very busy client
   - [ ] the network
   - [ ] the database

   <details><summary>Answer</summary>

   Give the test a staging-only allowance or many test accounts, and report `429`s separately.

   </details>

5. <!-- q: open id="665baded" -->
   After a 2-minute spike, Mama Put's orders service took 20 minutes to recover, although traffic was back to normal straight away. Give three likely reasons and what you'd change for each.

   <details><summary>Answer</summary>

   A queue that outgrew capacity: thousands of requests accepted during the spike had to be worked through, and new ones waited behind them; shed load with an in-flight limit and `503`s instead of queueing without bound. Retries: clients and other services retried their failures, so the extra load continued long after the real spike; use backoff with jitter, a retry budget and circuit breakers. Something that broke and didn't heal: a connection pool or a cache that emptied and refilled slowly, or copies killed by memory limits or failed liveness probes during the spike and restarting one by one; size pools and limits for spikes, keep liveness about the process not its load, and test recovery time in the spike test so it's a number you watch.

   </details>

## Before moving on
<!-- bite: 51c8904b-287d-4831-b5ba-c049b3b5dbaa -->

Stress and spikes are minutes long. Some problems need hours to show: a leak that adds a few megabytes an hour, a table that grows, a pool that loses a connection each time something times out. [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]] runs a soak, adds a pool of real logins to the load, and loads WebSockets.

## Related
<!-- bite: bb692474-26c3-4145-a247-8e06a895cb71 -->

- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]]: open and closed models.
- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]: health checks that must survive a spike.
- [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]]: retries and breakers.

## About this lesson
<!-- bite: 70f8db2b-8b82-4824-9f2d-aff55f9dba39 -->

- **Level:** intermediate. Part 2 of 3 on load testing, backend section 15.
- **Checked:** the lab runs the menu server (50 a second) as a child process and asserts: stepping 20, 40, 60, 80 a second for 4 seconds each, the 40 step's p99 is under 150 ms, the 60 step's over 500 ms and the 80 step's higher still; ramping from 10 by 5 a second each second, the p99 first passes 200 ms between 45 and 70 a second; in a spike of 150 a second for 2 seconds, the queueing server refuses none and its p99 a second after the spike is over 1,000 ms, while with `MAX_IN_FLIGHT=20` over 30% are refused during the spike and the p99 a second after is under 100 ms. Step 7 is the learner's own and isn't in the lab.
