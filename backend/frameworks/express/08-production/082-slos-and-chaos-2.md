---
id: 2fd7faaf-a2ed-4a93-a6c3-3c0e8aefe6f5
---

# SLOs and Chaos 2: Breaking Things on Purpose

**Chaos testing means making a dependency slow, flaky or dead on purpose, in a controlled way, while you measure what customers would see.**

## Before you start
<!-- bite: 01d1b912-4f05-4486-b5c5-b173d27f68ef -->

You should have the SLOs, burn rates and budget from [[backend/frameworks/express/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]], the lunch rush from [[backend/frameworks/express/08-production/079-load-testing-1|Load Testing 1]], and the defences from [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] and [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching 1]].

The idea is taught in the core's [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]]; this lesson applies it to Mama Put.

After this lesson you will be able to:

1. Plan a chaos experiment: hypothesis, steady state, what to break, and when to stop.
2. Put Toxiproxy between the API and its dependencies, and add latency, hangs and cuts on command.
3. Run four experiments against Mama Put under load, and read the results in SLO terms.
4. Turn each finding into a fix, and make the experiments a habit.

## What chaos testing is
<!-- bite: f5cb1828-2301-4860-bcf2-90125cf2b092 -->

Calling Other Services Safely 1–3 gave Mama Put deadlines, retries, a circuit breaker for Paystack and a cache that falls back to Postgres. Every one of those defences was written, reviewed and tested with a fake that fails on cue. None has ever been seen working against a real slow database or a real hanging connection, under a real lunch rush. Do they hold? **Chaos testing finds out whether the defences you think you have actually work, before a real outage finds out for you.** It isn't random destruction. Each experiment starts with a written guess about what will happen, and the interesting result is the one where the guess was wrong.

This is part 2 of 2. Part 1 set the targets. This part uses them as the measure of whether the system coped.

## Where we stopped
<!-- bite: 85721eb2-a3a6-42fd-8078-12f98cf414e3 -->

Part 1 gave Mama Put three SLIs (placing an order, seeing the menu, payments settling), burn-rate alerts, and a budget. The budget says there's room to spend some of it on learning. The load tests can produce a lunch rush on demand. What's missing is a way to make Postgres slow, or Redis hang, while that lunch rush runs.

## Think of it like this
<!-- bite: e7420761-678d-4275-9abb-2af3774b2bf4 -->

A fire drill. Nobody sets the building on fire. But once a year the alarm goes off on purpose, everyone leaves, and someone times it and notes the door that was locked and the stairwell full of boxes. The day of a real fire is the worst day to discover the fire door doesn't open.

A good drill has rules: it's announced to the people in charge, it happens at a planned time, someone can stop it if a real emergency starts, and afterwards the locked door gets fixed.

**Where the picture stops working.** A fire drill tests people. Chaos experiments mostly test software, which can be drilled every week, at lunchtime load, in a copy of the building.

## Terms used in this lesson
<!-- bite: c36ff35a-8f40-4639-8a19-ab85c855d9da -->

1. **Steady state**: This is what "normal" looks like, in numbers: the SLIs and their usual values during the lunch rush.
2. **Hypothesis**: This is the written guess before an experiment: "with X broken, the SLIs stay within Y, because of defence Z".
3. **Blast radius**: This is how much of the system, and how many customers, an experiment can affect.
4. **Toxic**: This is one kind of trouble Toxiproxy adds to a connection: latency, a hang (no data passes), a slow trickle, or a reset.
5. **Game day**: This is a planned session where the team runs experiments together and practises the runbooks.

## Step 1: rules before anything breaks
<!-- bite: 30c9141e-5300-4126-ab41-44c739ee3e27 -->

Write the rules in `chaos/README.md`, and keep to them:

1. **Staging first, always.** Experiments run against the load-test environment from Load Testing 1, a full copy of the system, under the lunch-rush load. Production experiments come much later, if ever, and only with a tiny blast radius.
2. **One thing at a time.** One toxic, one dependency. Two at once and you can't tell which caused what.
3. **Hypothesis first, in writing.** Afterwards, compare with what happened. A result you didn't predict is a finding.
4. **A way to stop.** Every experiment removes its toxic in a `finally`, and can be stopped with one command (`npm run chaos -- stop`), which removes every toxic.
5. **Everything is written up**, in `chaos/FINDINGS.md`: what was broken, what was expected, what happened in SLO terms, and what will change.

## Step 2: Toxiproxy
<!-- bite: 1f652511-b92f-4ff9-9599-ad5b011fac4f -->

**Toxiproxy** is a small proxy, made by Shopify for exactly this. Each dependency gets a proxy: the API connects to the proxy, the proxy connects to the real thing, and passes everything through untouched until you tell it otherwise.

`chaos/toxiproxy.json` lists the proxies:

```json
[
  { "name": "postgres",    "listen": "0.0.0.0:25432", "upstream": "host.docker.internal:5432", "enabled": true },
  { "name": "cache-redis", "listen": "0.0.0.0:26379", "upstream": "host.docker.internal:6380", "enabled": true },
  { "name": "paystack",    "listen": "0.0.0.0:24010", "upstream": "host.docker.internal:4010", "enabled": true }
]
```

```bash
docker run -d --name toxiproxy --add-host host.docker.internal:host-gateway \
  -p 8474:8474 -p 25432:25432 -p 26379:26379 -p 24010:24010 \
  -v "$PWD/chaos/toxiproxy.json:/config/toxiproxy.json:ro" \
  ghcr.io/shopify/toxiproxy -host=0.0.0.0 -config=/config/toxiproxy.json
```

(Pin a version tag in real use.) Then the load environment's API `.env` points at the proxies instead of the real services: `DATABASE_URL=postgres://...@localhost:25432/mama_put`, `CACHE_REDIS_URL=redis://localhost:26379`, `PAYSTACK_BASE_URL=http://localhost:24010`. Nothing else changes; the API doesn't know.

## Seeing where Toxiproxy sits
<!-- bite: 072a8c20-378f-461b-9052-523064e8b2fc -->

Between the API and each of its dependencies, controlled from the side.

![Toxiproxy sits between the API and what it depends on: the API reaches Postgres at localhost:25432, the cache Redis at localhost:26379 and the fake Paystack at localhost:24010; a chaos script adds a toxic, latency, timeout or cut, through Toxiproxy's own API on 8474, while k6 sends the lunch rush](../../../images/ex-toxiproxy.svg)

## Step 3: the experiment runner
<!-- bite: a32bb4d8-c185-433c-9b0f-0db4dc8d7608 -->

Toxiproxy has an HTTP API on port 8474. `chaos/toxi.ts` wraps the three calls we need:

```ts
const TOXI = process.env.TOXIPROXY_URL ?? "http://localhost:8474";

export async function addToxic(proxy: string, name: string, type: string, attributes: Record<string, number>) {
  const res = await fetch(`${TOXI}/proxies/${proxy}/toxics`, {
    method: "POST",
    body: JSON.stringify({ name, type, stream: "downstream", toxicity: 1, attributes }),
  });
  if (!res.ok) throw new Error(`toxiproxy: ${res.status} ${await res.text()}`);
}

export async function removeToxic(proxy: string, name: string) {
  await fetch(`${TOXI}/proxies/${proxy}/toxics/${name}`, { method: "DELETE" });
}

export async function setEnabled(proxy: string, enabled: boolean) {          // false = connections refused
  await fetch(`${TOXI}/proxies/${proxy}`, { method: "POST", body: JSON.stringify({ enabled }) });
}
```

And `chaos/run.ts` runs one experiment the same way every time, while the lunch rush runs at a steady 40 visits a second (`constant-arrival-rate`):

```ts
export async function experiment(e: { name: string; hypothesis: string; inject: () => Promise<void>; undo: () => Promise<void> }) {
  console.log(`${e.name}\nhypothesis: ${e.hypothesis}`);
  const before = await slis("5m");                   // steady state, read from Prometheus's HTTP API
  try {
    await e.inject();
    await sleep(10 * 60_000);                        // 10 minutes broken
    console.log("during", await slis("10m"));
  } finally {
    await e.undo();                                  // always, even on Ctrl+C or an error
  }
  await sleep(5 * 60_000);
  console.log("before", before, "after", await slis("5m"));
}
```

`slis()` asks Prometheus (`GET /api/v1/query`) for part 1's recording rules: the error ratio and burn rate of each SLI over the window. So every experiment is reported in the same words as an incident: **how much budget would this have cost?**

## Step 4: experiment 1, Paystack hangs
<!-- bite: 4982b324-4aca-4522-b50e-2608b9cd9ce5 -->

**Hypothesis**: "With Paystack answering after 5 seconds, Calling Other Services Safely 2's breaker opens, and checkout answers `payments-unavailable` quickly. Orders themselves are unaffected."

```ts
inject: () => addToxic("paystack", "slow", "latency", { latency: 5000 }),
undo:   () => removeToxic("paystack", "slow"),
```

**What happens**: the breaker **never opens**. Calling Other Services Safely 2's Paystack client waits up to 10 seconds, and Paystack answers in 5. Every call succeeds, slowly. The breaker counts failures, and there aren't any. So every checkout takes over 5 seconds, every one is "bad" for the order SLI (over 800 ms), and since one in two order-SLI requests is a checkout, about half the SLI is bad: a burn rate around 0.5 ÷ 0.005 = 100. The fast-burn alert fires in minutes. The defence was there, and it didn't defend.

**The finding**: slow is worse than down (Calling Other Services Safely 2's own lesson), and the Paystack client's deadline was too generous. Paystack normally answers in well under a second.

**The fix**: the Paystack deadline becomes **2 seconds**, and a timeout counts as a breaker failure. Run it again: the first few checkouts wait 2 seconds, the breaker opens after 5 timeouts, and from then on checkout answers `502 payments-unavailable` at once. The SLI is still burning (a customer who can't pay can't order), but the answer is fast and honest, the event loop isn't holding thousands of waiting calls, and the breaker's half-open probe notices the moment Paystack recovers.

## Step 5: experiment 2, a slow database
<!-- bite: 2800b49a-2583-4589-b8fc-737872650f56 -->

**Hypothesis**: "With 200 ms added to every Postgres round trip, orders slow down but stay within 800 ms at lunch."

```ts
inject: () => addToxic("postgres", "slow", "latency", { latency: 200 }),
```

**What happens**: the lunch rush falls over. Not slowly: the order latency climbs and keeps climbing for the whole ten minutes. The arithmetic shows why:

![Each order makes 5 trips to Postgres while holding one of 10 pool connections; with 10 ms a trip the pool can do 200 orders a second; with 100 ms added, 18.2; with 200 ms added, 9.52, below the lunch rush's 10, so orders queue without limit](../../../images/ex-chaos-pool.svg)

Placing an order makes 5 round trips while holding a pool connection (`BEGIN`, the stock update, the insert, the outbox row, `COMMIT`). At 10 ms each, a connection is held 50 ms, so 10 connections do 200 orders a second: plenty. At 210 ms each, it's held 1.05 seconds, and 10 connections do 9.52 a second. The lunch rush sends 10. That's Load Testing 2's cliff, reached from the other side: the capacity fell below the load. And `pg.Pool` has no limit on how long a request waits for a connection, so the queue grows until clients give up.

At +100 ms the pool still keeps up (18.2 a second), so the hypothesis was right about small slowdowns and wrong about big ones. A database 200 ms away isn't fanciful: it's what you get if the database is in Europe and the API in Lagos.

**The fixes**:

1. `connectionTimeoutMillis: 2000` on the pool: a request that can't get a connection in 2 seconds fails with a fast 503 instead of waiting forever. (Load Testing 2's shedding, for the pool.)
2. **Fewer round trips** on the busiest path: the stock update, the order insert and the outbox row become one statement with CTEs (`WITH taken AS (UPDATE ... RETURNING ...), placed AS (INSERT ... ) INSERT INTO outbox ...`). Two round trips instead of five lifts the +200 ms capacity from 9.52 to about 24 orders a second.
3. A ticket alert on `pg_pool_waiting` above zero for 5 minutes: the cause behind this kind of burn.

## Step 6: experiment 3, the cache, two ways
<!-- bite: a8a04d2c-84a2-45ef-98c0-677d738377d2 -->

**Hypothesis**: "With the cache Redis gone, the menu is served from Postgres (Caching with Redis 1's fallback), and stays under 300 ms."

There are two very different ways for Redis to be "gone", and this experiment runs both:

```ts
// 3a: refused. Connections are rejected at once, like a crashed server.
inject: () => setEnabled("cache-redis", false),

// 3b: hanging. Connections stay open but no data comes back, like a network fault.
inject: () => addToxic("cache-redis", "hang", "timeout", { timeout: 0 }),
```

**What happens**:

1. **Refused**: exactly as hoped. ioredis fails at once (Caching with Redis 1 turned off its offline queue), `getOrLoad` falls through to Postgres, and the menu answers in about 20 ms. The SLI doesn't move.
2. **Hanging**: every menu request waits for Caching with Redis 1's **200 ms** command timeout before falling through. The menu's p95 goes from about 5 ms to about 230 ms. Still under 300, so the SLI survives, but only just: any other slowness on top of it and the menu misses its target. And every one of those 200 ms waits is a request held in memory.

**The finding**: a fallback that runs **after** a timeout makes every request pay the timeout. **The fix**: wrap the cache in Calling Other Services Safely 2's breaker. After 5 timeouts in 10 seconds it opens, and for 15 seconds `getOrLoad` skips Redis entirely and goes straight to Postgres. With the breaker, a hanging Redis costs a few hundred slow requests, not ten minutes of them.

## Step 7: experiment 4, notifications stops
<!-- bite: 312599a2-2fd4-4d31-a262-5580190a6d1e -->

**Hypothesis**: "With notifications stopped for 5 minutes, no SLI moves; receipts arrive late, not never."

This one needs no proxy: stop the notifications process (Ctrl+C in its terminal) to inject, and start it again to undo. The script version sends it `SIGTERM` by its process id.

**What happens**: just that, which is the good news. The API keeps writing events to the outbox, the relay keeps putting them on the stream, and they wait there for notifications' consumer group:

![Notifications stopped for 5 minutes at 2 order events a second: 600 events wait in the stream, nothing is lost, and when it comes back it handles 50 a second while 2 more arrive, so it catches up in 12.5 s; receipts arrive late, not never](../../../images/ex-chaos-backlog.svg)

That's Splitting Out a Microservice 2's whole reason for events and the outbox, seen working: one service down, the others don't notice.

**The finding** is about watching, not about the code: **no alert fired**. `outbox_unpublished` stayed at zero (the relay was fine; it's the consumer that stopped), and nothing measured how far behind a consumer group is. If notifications had stayed down all afternoon, the first sign would have been customers asking where their receipts were.

**The fix**: a gauge in the worker, `stream_consumer_lag{group}`, set every 15 seconds from Redis's `XINFO GROUPS events:orders` (its `lag` field), and a ticket alert when any group is more than 500 events behind for 10 minutes.

## Step 8: making it a habit
<!-- bite: c6bcc9f9-e91c-4058-8aff-a783ddbb52ea -->

Four experiments found three real problems that every review had missed. That's typical, and it's why experiments aren't a one-off:

1. **Keep them as scripts**: `npm run chaos -- paystack-slow`, `db-slow`, `cache-refused`, `cache-hang`, `notifications-down`. Each is a file in `chaos/experiments/`.
2. **Run one before every big release**, and all of them after any change to a defence (a timeout, a breaker setting, a pool size).
3. **A game day each quarter**: the team runs them together in staging, and whoever is on call practises the runbook for each alert that fires. Time how long it took to notice and to explain.
4. **Add experiments when incidents teach you something.** Every real outage is a hypothesis you didn't think to test.

## The TypeScript in this lesson
<!-- bite: 1c194d4b-a89c-44a6-95d6-957f71ed0ab9 -->

1. **`attributes: Record<string, number>`**: an object whose keys are strings and values are numbers, like `{ latency: 200 }`, whatever the toxic's own settings are called.
2. **`e: { name: string; ...; inject: () => Promise<void> }`**: an object type written inline. `() => Promise<void>` means "a function that takes nothing and returns a promise you can await".
3. **`try { ... } finally { await e.undo() }`**: the toxic is removed whatever happens inside, including an error or the run being stopped.

## Your project so far
<!-- bite: 89b4b9ff-d6c6-40a4-97f3-14b38690beb4 -->

```text
mama-put/
├── chaos/                               ← NEW
│   ├── README.md                        ← the rules: staging, one thing at a time, hypothesis first
│   ├── FINDINGS.md                      ← the four experiments and their findings
│   ├── toxiproxy.json                   ← postgres, cache-redis and paystack proxies
│   ├── toxi.ts · run.ts                 ← Toxiproxy's API, and one experiment from start to finish
│   └── experiments/                     ← paystack-slow, db-slow, cache-refused, cache-hang, notifications-down
├── ops/alerts.yml                       ← pg_pool_waiting and stream_consumer_lag tickets
└── api/src/
    ├── payments/paystack.ts             ← 2 s deadline; timeouts count as breaker failures
    ├── db/pool.ts                       ← connectionTimeoutMillis: 2000
    ├── orders/orders.pg-repository.ts   ← placing an order in two round trips
    ├── shared/cache.ts                  ← a breaker around the cache Redis
    └── worker.ts                        ← stream_consumer_lag from XINFO GROUPS
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: fb768ea0-7f74-4625-9640-8357d625ea75 -->

1. **Breaking things without a hypothesis.** Then nothing can surprise you, and nothing is learned.
2. **Testing only "down".** Refused connections are the easy case. Hangs and slowness are where defences fail.
3. **A breaker that only counts errors.** If a slow call succeeds, the breaker never opens. Deadlines turn slowness into failures it can count.
4. **Only watching what the experiment broke.** Check that the right alert fired. An outage nobody is told about is a finding.
5. **A toxic left behind.** Remove it in `finally`, and have one command that removes them all.

## Check your understanding
<!-- bite: ef87358e-dbbd-4435-84f7-9ead839544fc -->

Try each one before you open the answer.

1. <!-- q: mcq id="08f7c481" -->
   A client calls a partner with a 10-second timeout and a breaker that opens after 5 failures. The partner starts answering every call successfully, after 6 seconds. What does the breaker do?

   - [x] Nothing: no call fails, so it stays closed while every call takes 6 s
   - [ ] It opens after 5 calls
   - [ ] It goes half-open
   - [ ] It opens after 10 seconds

   <details><summary>Answer</summary>

   It stays closed. A breaker counts failures, and a 6-second success inside a 10-second timeout isn't one. A deadline close to the partner's normal speed turns the slowness into timeouts the breaker can count.

   </details>

2. <!-- q: mcq id="7152559d" -->
   Each order holds a pool connection for 4 database round trips. The pool has 20 connections. With 50 ms added to every round trip (from 5 ms to 55 ms), how many orders a second can the pool do?

   - [x] About 91
   - [ ] About 364
   - [ ] About 1,000
   - [ ] About 20

   <details><summary>Answer</summary>

   Each order holds a connection for 4 × 55 ms = 220 ms. 20 connections ÷ 0.22 s ≈ 91 orders a second. (Before the slowdown: 4 × 5 = 20 ms each, so 1,000 a second.)

   </details>

3. <!-- q: open id="4267b54e" -->
   The cache Redis is "down" in two experiments: once with connections refused, once with connections that stay open but never answer. Caching with Redis 1's command timeout is 200 ms. Why does the second one slow the menu and the first doesn't?

   <details><summary>Answer</summary>

   A refused connection fails at once, so `getOrLoad` falls through to Postgres immediately. A hanging connection fails only when the 200 ms timeout runs out, so every menu request waits 200 ms before falling through. A breaker around the cache fixes it: after a few timeouts it skips Redis for a while.

   </details>

4. <!-- q: mcq id="d657c339" -->
   A consumer is stopped for 8 minutes while 3 events a second arrive. When it restarts it handles 40 a second. How long until it has caught up?

   - [x] About 39 s
   - [ ] 36 s
   - [ ] 12 s
   - [ ] 8 minutes

   <details><summary>Answer</summary>

   3 × 480 s = 1,440 events wait. It clears 40 − 3 = 37 a second of backlog, so 1,440 ÷ 37 ≈ 39 s.

   </details>

5. <!-- q: open id="e3ccae61" -->
   Experiment 4 stopped notifications for 5 minutes, no SLI moved, and receipts all arrived. Why is it still written up as a finding?

   <details><summary>Answer</summary>

   Because no alert fired. The outbox gauge watches the relay, not the consumer, and nothing measured how far behind notifications' consumer group was. Had it stayed down all afternoon, customers would have noticed before the team. The fix is a consumer-lag gauge and a ticket alert.

   </details>

## Practice
<!-- bite: 9ff51308-bc29-4d8c-9045-176cfc16dcb3 -->

1. Start Toxiproxy with the three proxies, point the load environment's API at them, and check the lunch rush still passes with no toxics.
2. Write `toxi.ts`, `run.ts` and the five experiments, with `npm run chaos -- stop`.
3. Run each experiment, write the hypothesis and the result in `FINDINGS.md` in SLO terms, then make the fixes and run each one again.

**Done when** each experiment has a before-and-after entry in `FINDINGS.md`; after the fixes, Paystack at 5 s gives fast `502`s once the breaker opens, the hanging cache costs seconds rather than the whole experiment, the +200 ms database refuses quickly instead of queueing, and stopping notifications fires the consumer-lag ticket within 10 minutes; and `npm run chaos -- stop` leaves no toxics behind.

## Before moving on
<!-- bite: a723c915-9dce-4c2d-9e1b-d3f5e75a0717 -->

The defences have now been seen working, and three that didn't quite work have been fixed: a deadline too generous for the breaker, a pool with no wait limit, and a fallback that paid a timeout on every request. Each fix came from a written guess that turned out wrong.

These were failures of the machinery. But your list from the start of this subject had other failures in it, the ones **customers** cause: signing up twice with the same email, five wrong passwords in a row, asking for three reset links and clicking the oldest, logging out and pressing back. Mama Put doesn't even have password reset yet. Which of those does it survive?

**Next:** [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1: Accounts and Sessions]]. Your scenarios as tests, starting with accounts, and the password reset and session ending they need.

## Related
<!-- bite: 1de30712-c577-450a-be88-b8a087a8a448 -->

- [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]] in the core: a chaos proxy, timeouts, retries and a breaker, measured
- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience Patterns]]: timeouts, retries, breakers and bulkheads as patterns
- [[backend/frameworks/express/08-production/081-slos-and-chaos-1|Previous: SLOs and Chaos 1]]

## About this lesson
<!-- bite: a025a3ff-4a38-432c-aeac-c3be202d0bfe -->

**Level:** Advanced. Lesson 82, part 2 of 2 on SLOs and chaos, in [[backend/frameworks/express/index|Express]]. Covers rules for experiments (staging, one change, hypothesis, a way to stop, write-ups), Toxiproxy proxies and its HTTP API, an experiment runner that reports in SLO terms, four experiments (Paystack slow, Postgres +200 ms, cache Redis refused and hanging, notifications stopped) with their findings and fixes (a 2 s Paystack deadline counted by the breaker, `connectionTimeoutMillis` and fewer round trips, a breaker around the cache, a consumer-lag gauge), and making experiments a habit with game days. Added on 2026-12-10 as one of the missing Mama Put steps. Written against Toxiproxy 2; not run yet (see the subject's live-run list), so each "what happens" is the predicted result, to be checked against the real run.
