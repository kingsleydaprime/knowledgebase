---
id: e2cdf62d-2ccc-4b48-8f73-8b29f0250587
---

# Load Testing 1: k6 and the Lunch Rush

**Load testing is sending your system the traffic you expect (and a bit more), in a place where breaking it is safe, to learn where it bends and where it breaks — with pass/fail thresholds written down before the run.**

## Before you start
<!-- bite: d420005c-759c-415e-af0b-675175a06f0f -->

You should have the whole system from [[backend/frameworks/fastapi/07-more-than-one-service/074-cqrs-2|CQRS 2]] running through the gateway, metrics from [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2]], and the loop-lag probe from [[backend/frameworks/fastapi/08-production/078-profiling|Profiling]].

After this lesson you will be able to:

1. Set up a safe load environment: a copy of the system, a fake Paystack, console channels, seeded data.
2. Write k6 smoke and visit tests with thresholds written down *before* the run.
3. Send a lunch rush as an **arrival rate**, and read the results against Prometheus.

## What load testing is
<!-- bite: 638f8044-bc85-4284-889a-0a720e9292fc -->

Mama's lunch rush is real traffic, and it arrives whether our server is ready or not. So how many visits a second can Mama Put actually take — and how would we know before customers do? Load testing is not "hammer it and see". The thresholds come first; the run just answers them.

This is part 1 of 2. Here we build the safe place, write the smoke test and the lunch rush. Part 2 finds the exact cliff, survives a spike, soaks overnight, and loads the chat.

## Where we stopped
<!-- bite: da503469-82ff-437c-9f84-a49acbdeb969 -->

Every measurement so far came from one request at a time on a laptop. Lunchtime is thousands of them at once, sharing one event loop, one pool of 10 Postgres connections, one kitchen limit that counts plates across all of them. The numbers that will actually break are the ones nobody has measured under concurrency: loop lag, pool waits, the outbox backlog.

## Think of it like this
<!-- bite: d63668ea-b7dd-4d89-b42d-633f7d738f2d -->

Mama doesn't wait for the December rush to discover her pot is too small. She cooks for 500 people the day before, times everything, and writes down what ran out first: the pot, the plates, the gas, or Mama herself.

A load test is that practice service. The thresholds are the recipe written first: if the jollof is late, the test failed, whatever the excuse.

**Where the picture stops working.** Mama's practice cooks real food that real people then eat. A load test's traffic is synthetic — which is exactly why it must be shaped like real traffic (arrival rates, think time, mixes), or it measures a rush that will never happen.

## Terms used in this lesson
<!-- bite: 3ee02370-6be7-470d-a45c-b861a712e208 -->

1. **Virtual user (VU)**: This is one simulated customer in k6, running your script in a loop.
2. **Arrival rate**: This is how many *new* visits start per second, whatever earlier ones are doing. The **open model**.
3. **Closed model**: This is a fixed number of VUs looping on their own pace. It lies under slowness (Step 6).
4. **Threshold**: This is a pass/fail rule written into the test (`p(95)<300`), evaluated by k6 at the end; a failed threshold exits non-zero.
5. **Think time**: This is the `sleep` between a simulated customer's requests — the human reading the menu.

## Step 1: a safe place to test
<!-- bite: 1702964b-a282-47b3-a541-18deba23f182 -->

A load test is a lot of real requests. Before writing one, decide **where** they go, and what they must never touch.

1. **Never production.** A load test is a controlled attack on yourself. It goes to a copy of the system: the whole Compose-style stack (API, worker, notifications, gateway, Postgres, both Redis) on a machine like production's.
2. **Never the real Paystack.** Thousands of checkout requests to Paystack's test API would be rude, rate-limited, and would measure Paystack's speed instead of ours. Payments and Webhooks 1's client reads its address from a new setting, `PAYSTACK_BASE_URL` (default `https://api.paystack.co`), and the load environment points it at a fake.
3. **Never real messages.** Notifications uses the console channels from Splitting Out 4, so 66,000 visits don't send real SMS.
4. **Your laptop's numbers are for comparing, not for promising.** When k6 and the whole system share one laptop, they fight for the same CPU. Use laptop runs to compare one change against another; use a separate load machine to say "we handle 40 visits a second".

The fake Paystack is a tiny second FastAPI app in the load environment (`load/fakes/paystack.py`), started beside the stack, answering like Paystack after a realistic pause:

```python
import asyncio
import secrets

from fastapi import FastAPI

app = FastAPI()


@app.post("/transaction/initialize")
async def initialize(body: dict):
    await asyncio.sleep(0.3)                 # Paystack takes a few hundred ms; so do we
    reference = f"fake-{secrets.token_hex(6)}"
    return {
        "status": True, "message": "Authorization URL created",
        "data": {"authorization_url": f"https://checkout.example/{reference}",
                 "access_code": reference, "reference": reference},
    }
```

(Why a second app and not a test double? Because the load test exercises the *real* client over a real socket — `httpx` timeouts, the batch-7 lifespan client, the works. A fake transport would measure our test harness instead. The ASGITransport fakes from Testing 1 remain the unit-test tool; load tests want the network included, honestly.)

## Step 2: test data and the test's own settings
<!-- bite: 45a4df9a-ddaa-4941-a5e1-3cebb19404e2 -->

The test needs customers to log in as, and dishes that don't run out.

1. **Customers**: `load/seed.sql` inserts 500 customers, `load-0001@mamaput.test` to `load-0500@mamaput.test`, all with the same password hash (made once with Authentication 1's argon2 hasher in a one-off script), so seeding doesn't spend minutes hashing.
2. **Dishes**: the seed sets `portions_left = 1000000` on every dish. A test that sells out in the first minute measures the sold-out answer, not the order path.
3. **The kitchen limit** from Transactions and Isolation 2 (30 plates waiting) is a service constant in this subject. The load environment raises it via settings (Production Config 1 makes it a config value), because we're measuring how many orders the **software** can take across Mama's planned branches, not how fast one pot cooks.
4. **The rate limits** from Security 1, now at the gateway, would stop a test that comes from one address after 600 requests. The load environment's gateway gets a higher `GENERAL_RATE_LIMIT`. Never change the login limit, though: the test logs in only once per customer (Step 4), so it never needs to.

Write these down in `load/README.md`. A load result means nothing unless you know what it ran against.

## Step 3: k6, and a smoke test
<!-- bite: 8d8392b3-f5fd-466d-a362-6dbfc31afcb4 -->

**k6** is a load testing tool from Grafana Labs. You write the test in JavaScript; k6 runs it with thousands of virtual users and counts everything. It runs in Docker, so there's nothing to install:

```bash
docker run --rm -i --add-host host.docker.internal:host-gateway \
  -v "$PWD/load:/load" -e BASE_URL=http://host.docker.internal:8080 \
  grafana/k6 run /load/smoke.js
```

(Pin a version tag in real use, as with every image.) `load/smoke.js` is the simplest test: one user, one minute, every important route once.

```js
import http from "k6/http";
import { check, sleep } from "k6";

const BASE = __ENV.BASE_URL;

export const options = {
  vus: 1,
  duration: "1m",
  thresholds: { checks: ["rate==1"], http_req_failed: ["rate==0"] },
};

export default function () {
  const menu = http.get(`${BASE}/v2/menu`, { tags: { name: "menu" } });
  check(menu, { "menu is 200": (r) => r.status === 200, "menu has dishes": (r) => r.json("data").length > 0 });
  sleep(1);
}
```

Run the smoke test after every change to a load test, and before every bigger run. If one user gets errors, a thousand will only make it harder to see why.

## Step 4: one customer's visit
<!-- bite: c425d3f0-4029-49ab-b717-b36ea24b956d -->

A real lunch isn't one route hammered. It's a **mix**: everyone opens the menu, most look at a dish, one in four orders and pays, and those who ordered check on it. `load/lib/visit.js` writes that down:

```js
import http from "k6/http";
import { check, sleep } from "k6";
import { uuidv4 } from "https://jslib.k6.io/k6-utils/1.4.0/index.js";

const BASE = __ENV.BASE_URL;

export function visit(customers) {
  const me = customers[Math.floor(Math.random() * customers.length)];
  const auth = { headers: { Authorization: `Bearer ${me.token}`, "Content-Type": "application/json" } };

  const menu = http.get(`${BASE}/v2/menu`, { tags: { name: "menu" } });
  check(menu, { "menu 200": (r) => r.status === 200 });
  const dishes = menu.json("data");
  const dish = dishes[Math.floor(Math.random() * dishes.length)];
  sleep(2 + Math.random() * 4);                          // reading the menu

  http.get(`${BASE}/v2/menu/${dish.id}`, { tags: { name: "dish" } });
  sleep(1 + Math.random() * 2);

  if (Math.random() >= 0.25) return;                      // 3 in 4 only look

  const order = http.post(`${BASE}/v2/orders`, JSON.stringify({ dish_id: dish.id, quantity: 1 }),
    { ...auth, headers: { ...auth.headers, "Idempotency-Key": uuidv4() }, tags: { name: "order" } });
  if (!check(order, { "order 201": (r) => r.status === 201 })) return;
  const id = order.json("data.id");

  const pay = http.post(`${BASE}/v2/orders/${id}/payments`, null,
    { ...auth, headers: { ...auth.headers, "Idempotency-Key": uuidv4() }, tags: { name: "pay" } });
  check(pay, { "checkout link": (r) => r.status === 201 });

  for (let i = 0; i < 2; i++) {                           // "is my food ready?"
    sleep(5);
    http.get(`${BASE}/v2/orders/${id}`, { ...auth, tags: { name: "order-status" } });
  }
}
```

Three habits in there:

1. **Every request has a `name` tag.** `/v2/orders/42` and `/v2/orders/43` must count as one route, `order-status`, exactly like Observability 2's route label.
2. **`sleep` is the customer thinking.** Without it, each visit would hammer the server in a few milliseconds, which no human does.
3. **Each order gets a new idempotency key**, as the real app does for each new tap (Idempotency 1).

The tokens come from `setup()`, which k6 runs once before the test: it logs in 50 of the seeded customers and hands their tokens to every virtual user. Logging in on every visit would make the test mostly measure argon2 (Load Testing 2 does that on purpose).

## Step 5: the lunch rush, as an arrival rate
<!-- bite: 58717872-5d3b-4617-9bcc-b76ab877a80f -->

The lunch rush test, `load/lunch-rush.js`:

```js
import http from "k6/http";
import { visit } from "./lib/visit.js";

export const options = {
  scenarios: {
    lunch: {
      executor: "ramping-arrival-rate",          // new visits arrive at a rate: the open model
      startRate: 0,
      timeUnit: "1s",
      preAllocatedVUs: 500,
      maxVUs: 800,
      stages: [
        { duration: "10m", target: 40 },           // 12:00 to 12:10: building up
        { duration: "20m", target: 40 },           // the busy half hour
        { duration: "5m", target: 0 },             // done
      ],
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.01"],                          // fewer than 1% errors
    "http_req_duration{name:menu}": ["p(95)<300"],
    "http_req_duration{name:order}": ["p(95)<800"],
    "http_req_duration{name:pay}": ["p(95)<1500"],          // includes Paystack's 300 ms
    dropped_iterations: ["count==0"],                        // k6 itself kept up
  },
};

export function setup() {
  const customers = [];
  for (let i = 1; i <= 50; i++) {
    const email = `load-${String(i).padStart(4, "0")}@mamaput.test`;
    const r = http.post(`${__ENV.BASE_URL}/v2/auth/login`, JSON.stringify({ email, password: __ENV.LOAD_PASSWORD }),
      { headers: { "Content-Type": "application/json" } });
    customers.push({ token: r.json("data.access_token") });
  }
  return customers;
}

export default function (customers) {
  visit(customers);
}
```

Why 500 virtual users for 40 visits a second? Each visit takes about 12 seconds (the sleeps plus the requests). If 40 visits start every second and each lasts 12, about 40 × 12 = 480 are in progress at any moment, and each needs a virtual user. If k6 runs out, it can't start visits on time, and counts them in `dropped_iterations`. That threshold makes sure a failing **test** doesn't pass itself off as a passing **system**.

(The access tokens live 15 minutes and this test runs 35. In `visit`, refresh a token when a request gets `401`, or keep the test under 15 minutes. Load Testing 2's token pool does this properly.)

## Seeing the rush
<!-- bite: 81dd0f2b-dd35-4c06-9395-ad083bebd071 -->

The shape the test sends, and the arithmetic behind its totals.

![The lunch-rush test: visits a second rise from 0 to 40 over 10 minutes, stay at 40 for 20 minutes, and fall to 0 over 5; total (600 x 20 avg) + (1200 x 40) + (300 x 20 avg) = 66,000 visits; at the peak 40 / 4 = 10 orders a second; in-flight visits 40 x 12 s = about 480, hence 500 pre-allocated VUs](../../../images/fa-lunch-shape.svg)

## Step 6: why an arrival rate, not a number of users
<!-- bite: 3633a283-14fd-4f9a-b33d-d2d4c0f00f51 -->

The easy way to write a load test is "100 users, each looping as fast as they can". That's the **closed model**, and it lies in a particular way: when the server slows down, each user waits longer for its answer, so it sends fewer requests. The test backs off at exactly the moment the server is struggling.

Ten looping users send 10 ÷ 0.25 s = 40 requests a second while answers take 250 ms, but only 10 ÷ 2 s = 5 a second when answers take 2 s, so the test eases off just when the server struggles. An arrival rate (open model) keeps sending 40 a second, like real customers who don't know the server is slow.

The closed model's report would say "5 requests a second, all answered", and look fine. Real customers on their phones don't know the server is slow. They keep arriving, 40 a second, and a queue builds. The arrival rate (`ramping-arrival-rate`, `constant-arrival-rate`) keeps arriving, so the queue shows up in the test, where you want to see it.

## Step 7: reading the results — and the Python cliff
<!-- bite: a7486829-87a5-49cd-9076-af2fa03f3d69 -->

When the test ends, k6 prints a summary: each threshold with ✓ or ✗, and every metric's percentiles, per `name` tag. A run is a **pass** only if every threshold passed. k6 exits with a non-zero code when one fails, so a script or CI can tell.

But the summary only says what the customers saw. **Why** is in Prometheus, during the run. Watch, side by side:

1. Observability 2's **RED** graphs, per route;
2. **Loop lag** (`loop_lag_seconds` from Profiling): if it climbs, our Python is the bottleneck — and in this subject that is the *first* signal to overload, earlier than any pool or CPU graph, because one blocked loop stalls every awaiter at once. There is no per-request thread to absorb a stall; lag *is* the cliff's edge in Python.
3. The **pool**: add a gauge (or derive from asyncpg pool stats) for connections waiting. If it's above zero for long, the 10 connections from Data with PostgreSQL 2 are the bottleneck;
4. **Postgres**: `pg_stat_activity` for active queries, and slow queries;
5. The **outbox backlog** from Observability 2: if events pile up, the relay can't keep up with the orders.

Then write it down in `load/RESULTS.md`: the date, the commit, where it ran, the settings changed for the test, each threshold's number, and one sentence on what was busiest. Next month's run is only useful if you can compare it with this one.

## The Python in this lesson
<!-- bite: 7834321d-f95a-432a-89c3-6296f7f21329 -->

k6 tests here are plain JavaScript, so there is no Python to explain in the *test* — two things in the *system under test* are Python-shaped and worth naming:

1. **`PAYSTACK_BASE_URL` on the injected `httpx` client**: batch 7's lifespan client takes its base URL from settings, so pointing it at the fake is a config change, not a code change — the same shape as `DATABASE_URL`.
2. **One loop, one cliff**: load failures in this subject surface first as `loop_lag_seconds`, not as CPU saturation. Threaded runtimes degrade across cores; a single event loop degrades all at once when it blocks or saturates. Watch lag before anything else.
3. **`asyncio` capacity is still Little's law**: in-flight = arrival rate × time-in-system, whatever the runtime. 100/s × 4 s = 400 in flight held resources — the arithmetic is language-independent; only the stall shape differs.

## Your project so far
<!-- bite: 2d6f0866-8ae1-48b1-a512-367598eddac3 -->

```text
mama-put/
└── load/
    ├── README.md            ← NEW: what the load environment is, settings changed, how to run
    ├── RESULTS.md           ← NEW: every run's numbers, written down
    ├── seed.sql             ← NEW: 500 customers, portions_left = 1000000
    ├── fakes/paystack.py    ← NEW: tiny FastAPI fake (300 ms pause, real socket)
    ├── smoke.js             ← NEW: one user, one minute, thresholds
    ├── lunch-rush.js        ← NEW: ramping-arrival-rate to 40/s, thresholds per route name
    └── lib/visit.js         ← NEW: one customer's visit (mix, think time, idempotency keys)
```

Only the new files are shown. The system itself gains one setting (`PAYSTACK_BASE_URL`) and one raised kitchen limit in the load environment.

## Common mistakes
<!-- bite: 23317a13-445c-4a70-aca0-57035bb64706 -->

1. **Testing production, or real Paystack.** A load test is a controlled attack; it belongs on a copy, against fakes, with console channels.
2. **Closed-model tests.** Looping users back off exactly when the server struggles, and report success. Arrival rates, always.
3. **No thresholds, or thresholds invented after.** Write pass/fail first (`p(95)<300` on menu), or every result looks fine.
4. **No think time.** A visit with no sleeps is a hammer, not a customer.
5. **Ignoring `dropped_iterations`.** If k6 itself couldn't start visits on time, the test measured k6, not the system.
6. **Not writing results down.** An unwritten run can't be compared, and uncompared numbers are decoration.

## Check your understanding
<!-- bite: a7a20413-383f-48a8-b4c2-f691a19ffd45 -->

Try each one before you open the answer.

1. <!-- q: exact id="e8f15cb0" answer="66000" accept="66,000" -->
   The rush ramps to 40 visits/s over 10 min, holds 20 min, falls over 5 min. How many visits in all? (10 min avg 20/s, hold 40/s, 5 min avg 20/s.)

   <details><summary>Answer</summary>

   66,000: 600 × 20 + 1,200 × 40 + 300 × 20 = 12,000 + 48,000 + 6,000 = 66,000 visits, peaking at 40 ÷ 4 = 10 orders a second.

   </details>

2. <!-- q: open id="4c268cdd" -->
   Why 500 pre-allocated VUs for a test peaking at 40 visits/s?

   <details><summary>Answer</summary>

   Each visit lasts ~12 s (sleeps plus requests), so at 40 arrivals/s about 40 × 12 = 480 visits are in flight at once, and each needs a VU to run it. Under-provision and k6 drops iterations — measuring itself instead of the system, which the `dropped_iterations` threshold catches.

   </details>

3. <!-- q: mcq id="0f76dadb" -->
   A closed-model test (10 looping users) reports "5 requests/s, all answered" while the server is struggling. Why is that report misleading?

   - [x] When answers take 2 s, the same 10 users can only send 10 ÷ 2 = 5/s — the test backed off exactly when the server struggled; real customers keep arriving
   - [ ] k6 rounds percentiles down
   - [ ] The thresholds were too loose
   - [ ] The fake Paystack was too slow

   <details><summary>Answer</summary>

   Closed-model load is self-throttling: slower answers mean fewer requests, so the overload never materialises in the test. An arrival-rate (open) model keeps offering 40/s and exposes the queue.

   </details>

4. <!-- q: open id="27f53efe" -->
   During the rush, menu p95 blows past 300 ms but Postgres is quiet. Which Prometheus signal do you check first in this subject, and what does it tell you?

   <details><summary>Answer</summary>

   `loop_lag_seconds` from Profiling's probe. In Python the first overload signal is the single loop stalling — one blocked or saturated loop delays every awaiter at once, before pools or CPU graphs move. Rising lag with quiet Postgres says: our own Python work is the bottleneck.

   </details>

5. <!-- q: gap id="9d5a37fc" answers="threshold" -->
   A load run only counts as a pass if every pre-written ___ passes; otherwise k6 exits non-zero.

   <details><summary>Answer</summary>

   Every pre-written **threshold** (`p(95)<300` on menu, `rate<0.01` failures, `dropped_iterations==0`). Thresholds are written before the run, or the run is just weather-watching.

   </details>

## Practice
<!-- bite: cfaf8b4b-ce7e-45ff-b666-9df6b2beb41d -->

1. Stand up the load environment (Compose stack + fake Paystack + seed + raised limits), run the smoke test, then the lunch rush.
2. Watch RED, loop lag, pool waiting and outbox backlog side by side during the run; write `RESULTS.md`.

**Done when** the smoke test passes on a clean stack; the rush completes 66,000 visits with thresholds green (or names exactly which threshold failed and what Prometheus says was busiest); `dropped_iterations` is 0; and `RESULTS.md` records date, commit, settings, and numbers for the next comparison.

## Before moving on
<!-- bite: 57e41fc2-d2d6-4ec3-a064-3cfc31c3c4dc -->

The rush is measurable now: 66,000 visits, thresholds written first, and the reasons behind any failure visible in metrics — with loop lag as this subject's first cliff signal.

But "passes at 40/s" is the beginning of the story. How far past 40 before it breaks, what happens in a spike, and what leaks over eight hours are the questions that actually keep Mama Put safe. Part 2 answers them.

**Next:** [[backend/frameworks/fastapi/08-production/080-load-testing-2|Load Testing 2: Stress, Spikes, Soaks and WebSockets]]. Finding the limit, surviving the spike, and running long enough to see leaks.

## Related
<!-- bite: 1cceec36-b04a-4bb0-816c-a276291df859 -->

- [[backend/frameworks/fastapi/08-production/078-profiling|Previous: Profiling]]
- [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2]] — the RED graphs read during the run
- [[backend/frameworks/fastapi/04-who-can-do-what/033-idempotency-2|Idempotency 2]] — the keys every visit-minted order carries

## About this lesson
<!-- bite: 30f19c89-c3fd-4ff7-8c10-b7799f05839b -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/079-load-testing-1|Load Testing 1]] in FastAPI idiom, and not run. Adaptations pinned: the fake Paystack is a tiny second FastAPI app (real socket, batch-7 lifespan client pointed at it via a new `PAYSTACK_BASE_URL` setting) rather than a test double, because load tests must include the real `httpx` path; seed data uses a single precomputed argon2 hash for 500 customers; the kitchen-limit and gateway rate-limit raises are load-environment settings recorded in `load/README.md`; the rush is an open-model ramping arrival rate (0→40/s, 66,000 visits asserted in-diagram), with this subject's cliff signal taught honestly — **loop lag first** (one Python loop stalls all awaiters at once; there is no thread pool to absorb it). Live-check risks: k6 arrival-rate executor behaviour against a single-loop server under saturation, fake-Paystack latency fidelity, token expiry mid-run (35-min test vs 15-min tokens), and `RESULTS.md` comparability across machines.
- **Level:** Advanced. Lesson 79, part 1 of 2 on load testing, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers a safe load environment with a fake Paystack over real sockets, seeded data and raised test-only limits, k6 smoke and visit mixes with named routes and think time, the lunch rush as an open-model arrival rate (66,000 visits, thresholds first), and reading results against RED, loop lag, pool waits and outbox backlog.
