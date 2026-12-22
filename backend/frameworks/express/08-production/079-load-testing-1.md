---
id: 162def29-93c5-4f29-9aa0-4f5ea5a3944e
---

# Load Testing 1: k6 and the Lunch Rush

**Load testing means sending the system many requests at once, shaped like real traffic, and measuring how fast and how correctly it answers.**

## Before you start
<!-- bite: 4fc1ad67-5252-4a37-b673-fa3cbac0a942 -->

You should have the profiling and event loop delay from [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|Profiling and the Event Loop]], Prometheus from [[backend/frameworks/express/08-production/076-observability-2|Observability 2]], and the gateway from [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|API Gateway]], since a load test goes through the same door as customers.

The ideas are taught in the core's [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]]; this lesson applies them to Mama Put with k6.

After this lesson you will be able to:

1. Name the kinds of load test and what each one is for.
2. Write k6 tests with an arrival rate, so they behave like a real crowd.
3. Prepare a safe place to load-test: fake Paystack, seeded customers, and limits set for the test.
4. Write pass and fail as thresholds before running, and read the results with Prometheus.

## What load testing is
<!-- bite: 209123be-91a4-43a1-b962-8214071831c7 -->

Mama is opening two more branches, and next month a radio presenter will mention Mama Put at 12 noon. Will the API cope with ten times today's lunch? Nobody knows, and "it was fine yesterday" is how systems fall over on their biggest day. So how do you find out before the customers do? **Load testing finds the failures that only happen when many people use the system together: a queue that builds, a pool that runs dry, a lock everyone waits for.** Ordinary tests send one request and check the answer. A load test asks what happens to the thousandth request when 999 others arrived in the same few seconds.

There are six common kinds. This lesson does the first two; [[backend/frameworks/express/08-production/080-load-testing-2|Load Testing 2]] does the rest.

1. **Smoke**: one user for a minute. Does the test itself work, and does the system answer at all?
2. **Average load**: a normal busy period, like lunch. Is it fast enough on an ordinary day?
3. **Stress**: more than normal, in steps. What gives first, and how?
4. **Spike**: a sudden jump, like the radio mention. Does it recover?
5. **Breakpoint**: raise the load until it fails. Where is the limit?
6. **Soak**: normal load for hours. Does anything grow slowly until it breaks?

## Where we stopped
<!-- bite: 2af4a6db-bb96-4710-8ffc-6a8a83752fef -->

Profiling made the event loop quick again, and Observability 2 gave us RED graphs (rate, errors, duration), loop delay and alerts. But all of it watches traffic that already happened. Today's lunch peak is a few orders a minute. Nobody has ever seen Mama Put under ten times that.

## Think of it like this
<!-- bite: dc407a77-0ef5-4e1e-850d-02f3152a8bd7 -->

Before opening a new branch, Mama doesn't wait for the first real lunch to find out the kitchen can't keep up. She invites thirty friends to come at noon on a Saturday, all at once, and orders like real customers would: some just look at the menu, some order, some ask "is my food ready?" every two minutes.

She writes down beforehand what counts as success: "everyone served within ten minutes, nobody given the wrong food". Then she watches where the queue forms. Is it the till, the pot, or the one person wrapping?

**Where the picture stops working.** Mama's friends wait politely when the queue is long. Real customers don't: they keep arriving whether or not the last ones were served. Step 3's arrival rate is how the test copies that.

## Terms used in this lesson
<!-- bite: ebfe4f11-f629-41c0-a44e-630026af4058 -->

1. **Virtual user (VU)**: This is one simulated customer in k6, running your test script again and again.
2. **Iteration**: This is one run of the script by a virtual user: here, one customer's visit.
3. **Closed model**: This is a test with a fixed number of users, each waiting for its answer before sending the next request.
4. **Open model**: This is a test where new visits arrive at a set rate, whether or not earlier ones have finished. Real customers are an open model.
5. **Threshold**: This is a pass or fail rule written into the test, such as "95% of menu requests under 300 ms".
6. **Percentile (p95)**: This is the time that 95% of requests were at or under. Observability 2 showed why it tells the truth where the average doesn't.

## Step 1: a safe place to test
<!-- bite: a1c14e93-82f8-4cf4-b8b7-49c993857bac -->

A load test is a lot of real requests. Before writing one, decide **where** they go, and what they must never touch.

1. **Never production.** A load test is a controlled attack on yourself. It goes to a copy of the system: the whole Compose-style stack (API, worker, notifications, gateway, Postgres, both Redis) on a machine like production's.
2. **Never the real Paystack.** Thousands of checkout requests to Paystack's test API would be rude, rate-limited, and would measure Paystack's speed instead of ours. Payments and Webhooks 1's client reads its address from a new setting, `PAYSTACK_BASE_URL` (default `https://api.paystack.co`), and the load environment points it at a fake.
3. **Never real messages.** Notifications uses the console channels from Splitting Out a Microservice 4, so 66,000 visits don't send real SMS.
4. **Your laptop's numbers are for comparing, not for promising.** When k6 and the whole system share one laptop, they fight for the same CPU. Use laptop runs to compare one change against another; use a separate load machine to say "we handle 40 visits a second".

The fake Paystack, `load/fakes/paystack.ts`, answers like Paystack after a realistic pause:

```ts
import http from "node:http";

http.createServer((req, res) => {
  if (req.method === "POST" && req.url === "/transaction/initialize") {
    setTimeout(() => {
      const reference = `fake-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      res.writeHead(200, { "Content-Type": "application/json" }).end(JSON.stringify({
        status: true, message: "Authorization URL created",
        data: { authorization_url: `https://checkout.example/${reference}`, access_code: reference, reference },
      }));
    }, 300);                                       // Paystack takes a few hundred ms; so do we
    return;
  }
  res.writeHead(404).end();
}).listen(4010);
```

## Step 2: test data and the test's own settings
<!-- bite: 71a533f0-9708-4fb9-bae6-6f46687f4398 -->

The test needs customers to log in as, and dishes that don't run out.

1. **Customers**: `load/seed.sql` inserts 500 customers, `load-0001@mamaput.test` to `load-0500@mamaput.test`, all with the same password hash (made once with Authentication 1's `argon2Hasher`), so seeding doesn't spend minutes hashing.
2. **Dishes**: the seed sets `portions_left = 1000000` on every dish. A test that sells out in the first minute measures the sold-out answer, not the order path.
3. **The kitchen limit** from Transactions and Isolation 2 (30 plates waiting) was a constant. It becomes a setting, `KITCHEN_PLATE_LIMIT`, default 30, which the load environment raises. We're measuring how many orders the **software** can take, across Mama's planned branches, not how fast one pot cooks.
4. **The rate limits** from Security 1, now in the gateway, would stop a test that comes from one address after 600 requests. The load environment's gateway gets a higher `GENERAL_RATE_LIMIT`. Never change the login limit, though: the test logs in only once per customer (step 4), so it never needs to.

Write these down in `load/README.md`. A load result means nothing unless you know what it ran against.

## Step 3: k6, and a smoke test
<!-- bite: 1151df05-5b14-415a-827e-ea2d99d4c640 -->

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
<!-- bite: 97319ef0-af3a-4bb1-bc07-ee1bf6dde8fa -->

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

  const order = http.post(`${BASE}/v2/orders`, JSON.stringify({ dishId: dish.id, quantity: 1 }),
    { ...auth, headers: { ...auth.headers, "Idempotency-Key": uuidv4() }, tags: { name: "order" } });
  if (!check(order, { "order 201": (r) => r.status === 201 })) return;
  const id = order.json("data.id");

  const pay = http.post(`${BASE}/v2/orders/${id}/payments`, null,
    { ...auth, headers: { ...auth.headers, "Idempotency-Key": uuidv4() }, tags: { name: "pay" } });
  check(pay, { "checkout link": (r) => r.status === 201 && r.json("data.checkoutUrl") });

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
<!-- bite: cda3eae0-52f9-4a5d-85b6-6664c27dd306 -->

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
    customers.push({ token: r.json("data.accessToken") });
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
<!-- bite: b910cbea-f29f-410a-8976-e2aac76201f4 -->

The shape the test sends, and the arithmetic behind its totals.

![The lunch-rush test: visits a second rise from 0 to 40 over 10 minutes, stay at 40 for 20 minutes, and fall to 0 over 5; 66,000 visits in all, and at the peak 10 orders a second](../../../images/ex-lunch-shape.svg)

## Step 6: why an arrival rate, not a number of users
<!-- bite: 10b0c503-4a5b-4f34-8a4c-ccbc45573867 -->

The easy way to write a load test is "100 users, each looping as fast as they can". That's the **closed model**, and it lies in a particular way: when the server slows down, each user waits longer for its answer, so it sends fewer requests. The test backs off at exactly the moment the server is struggling.

![Ten looping users (closed model) send 40 requests a second while answers take 250 ms, but only 5 a second when answers take 2 s, so the test eases off just when the server struggles; an arrival rate (open model) keeps sending 40 a second, like real customers who don't know the server is slow](../../../images/ex-open-closed.svg)

The closed model's report would say "5 requests a second, all answered", and look fine. Real customers on their phones don't know the server is slow. They keep arriving, 40 a second, and a queue builds. The arrival rate (`ramping-arrival-rate`, `constant-arrival-rate`) keeps arriving, so the queue shows up in the test, where you want to see it.

## Step 7: reading the results
<!-- bite: f21dc2ac-3215-417c-b0c9-cd8eba21e7d7 -->

When the test ends, k6 prints a summary: each threshold with ✓ or ✗, and every metric's percentiles, per `name` tag. A run is a **pass** only if every threshold passed. k6 exits with a non-zero code when one fails, so a script or CI can tell.

But the summary only says what the customers saw. **Why** is in Prometheus, during the run. Watch, side by side:

1. Observability 2's **RED** graphs, per route;
2. **event loop delay** (Profiling): if it climbs, our JavaScript is the bottleneck;
3. the **pool**: add a gauge for `pool.waitingCount` (requests waiting for a Postgres connection). If it's above zero for long, the 10 connections from Data with PostgreSQL 2 are the bottleneck;
4. **Postgres**: `pg_stat_activity` for active queries, and slow queries;
5. the **outbox backlog** from Observability 2: if events pile up, the relay can't keep up with the orders.

Then write it down in `load/RESULTS.md`: the date, the commit, where it ran, the settings changed for the test, each threshold's number, and one sentence on what was busiest. Next month's run is only useful if you can compare it with this one.

## The TypeScript in this lesson
<!-- bite: d3009c3e-1605-4ac1-b6a3-c9e1d6c5c833 -->

k6 tests here are plain JavaScript, so there are no types to explain. Two things look like TypeScript habits but aren't:

1. **`r.json("data.id")`**: k6's own helper that reads one field from a JSON answer by path.
2. **`{ ...auth, headers: { ...auth.headers, "Idempotency-Key": uuidv4() } }`**: spreads copy an object's fields into a new one, so each order's headers are the auth headers plus a fresh key, without changing `auth`.

The fake Paystack is TypeScript, run with Node like the rest of the project.

## Your project so far
<!-- bite: 3d227fe3-ede5-410e-9a0f-d14469c85c5f -->

```text
mama-put/
├── load/                                ← NEW: everything for load tests
│   ├── README.md                        ← where tests run, and the settings they change
│   ├── RESULTS.md                       ← one entry per real run
│   ├── seed.sql                         ← 500 customers, endless portions
│   ├── fakes/paystack.ts                ← answers /transaction/initialize after 300 ms
│   ├── lib/visit.js                     ← one customer's visit: menu, dish, 1 in 4 orders and pays
│   ├── smoke.js
│   └── lunch-rush.js                    ← 0 → 40 visits/s, 20 minutes at 40, with thresholds
├── gateway/src/config.ts                ← GENERAL_RATE_LIMIT setting
└── api/src/
    ├── config.ts                        ← PAYSTACK_BASE_URL, KITCHEN_PLATE_LIMIT
    └── shared/metrics.ts                ← pg_pool_waiting gauge
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b9703445-6bd6-467b-8bfe-9e4cccd06605 -->

1. **Testing against production, or the real Paystack.** Use a copy of the system and a fake.
2. **A fixed number of looping users.** It sends less when the server slows. Use an arrival rate.
3. **One route, no thinking time.** Real traffic is a mix with pauses. Write the visit.
4. **Deciding afterwards what "good" was.** Thresholds go in the test before the first run.
5. **Ignoring `dropped_iterations`.** If k6 couldn't keep up, the server wasn't really tested.
6. **Promising capacity from a laptop run.** k6 and the system share the CPU; compare changes with it, don't promise with it.

## Check your understanding
<!-- bite: 994c8af3-cbea-47fb-a36a-0365179b6c65 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1ae4ed03" -->
   A closed-model test runs 20 virtual users, each sending a request as soon as it gets the last answer. When answers take 100 ms, how many requests a second does it send? And when they take 4 s?

   - [x] 200 a second, then 5 a second
   - [ ] 20 a second both times
   - [ ] 200 a second both times
   - [ ] 5 a second, then 200 a second

   <details><summary>Answer</summary>

   20 / 0.1 = 200 a second when answers are fast, and 20 / 4 = 5 a second when they're slow. The test sends less exactly when the server is struggling, which is why real-crowd tests use an arrival rate.

   </details>

2. <!-- q: mcq id="ab73925e" -->
   An arrival-rate test starts 30 visits a second, and each visit lasts about 20 seconds. About how many virtual users must k6 have?

   - [x] About 600
   - [ ] 30
   - [ ] 50
   - [ ] 20

   <details><summary>Answer</summary>

   About 30 × 20 = 600 visits are in progress at once, and each needs a virtual user. With fewer, k6 can't start visits on time and counts them as `dropped_iterations`.

   </details>

3. <!-- q: open id="55bced82" -->
   A ramping-arrival-rate test goes from 0 to 60 visits a second over 5 minutes, stays at 60 for 10 minutes, then falls to 0 over 5 minutes. How many visits does it send in total?

   <details><summary>Answer</summary>

   The ramps are triangles: half of 60 × 300 s = 9,000 up, and the same 9,000 down. The flat part is 60 × 600 s = 36,000. Total: 9,000 + 36,000 + 9,000 = 54,000 visits.

   </details>

4. <!-- q: mcq id="9ded8b22" -->
   A lunch-rush run ends. Every latency threshold passed, but `dropped_iterations` is 4,200. What does that tell you?

   - [x] k6 couldn't start visits on time, so the system wasn't really sent the planned load
   - [ ] 4,200 requests failed on the server
   - [ ] The system dropped 4,200 orders
   - [ ] The test passed with room to spare

   <details><summary>Answer</summary>

   k6 ran out of virtual users (or CPU), so 4,200 visits never started. The latencies look good partly because the server got less traffic than planned. Give k6 more VUs or a bigger machine and run again.

   </details>

5. <!-- q: open id="f30a7d94" -->
   Why does the load environment point `PAYSTACK_BASE_URL` at a fake, instead of using Paystack's test keys?

   <details><summary>Answer</summary>

   Thousands of checkout requests would hit Paystack's rate limits, be rude to a partner, and measure Paystack's speed instead of ours. The fake answers like Paystack after a realistic 300 ms, so the test measures Mama Put and stays under our control.

   </details>

## Practice
<!-- bite: e49cb2da-2441-4d36-841c-15fede11bdc4 -->

1. Add `PAYSTACK_BASE_URL` and `KITCHEN_PLATE_LIMIT` to the API's config, `GENERAL_RATE_LIMIT` to the gateway's, and the `pg_pool_waiting` gauge.
2. Write `load/seed.sql`, the fake Paystack, `smoke.js` and `lunch-rush.js`.
3. Run the smoke test until it's clean, then the lunch rush (on a separate machine if you have one), with Prometheus open.
4. Write the first entry in `load/RESULTS.md`.

**Done when** the smoke test passes with every check at 100%; the lunch rush finishes with `dropped_iterations` at 0 and every threshold reported; `RESULTS.md` records the commit, the environment, each threshold's number, and which of loop delay, pool waiting, Postgres or the outbox was busiest; and nothing in the run reached the real Paystack.

## Before moving on
<!-- bite: 8c3e0e11-3838-45e6-bd20-f7b4811f1418 -->

Mama Put has a load test that behaves like a lunch crowd, with pass and fail written down first, and a record of the result. On a good day at 40 visits a second, you know whether the system keeps up, and which part is working hardest.

But a radio mention isn't a good day. What happens at 80 visits a second, or 200? Does the system slow down gently, or fall off a cliff? What if everyone arrives in the same minute? And what grows slowly over a long afternoon until something gives?

**Next:** [[backend/frameworks/express/08-production/080-load-testing-2|Load Testing 2: Stress, Spikes, Soaks and WebSockets]]. Find the limit, survive the spike, and run long enough to see what leaks.

## Related
<!-- bite: 9c888d3d-4465-403f-843c-c96739014f3a -->

- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]] in the core: a load generator built by hand, and closed versus open
- [[backend/frameworks/express/08-production/076-observability-2|Observability 2]]: the graphs to watch while a test runs
- [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|Previous: Profiling and the Event Loop]]

## About this lesson
<!-- bite: 1fdb15e5-d856-466d-8a74-cd2056a53af9 -->

**Level:** Advanced. Lesson 79, part 1 of 2 on load testing, in [[backend/frameworks/express/index|Express]]. Covers the six kinds of load test, a safe environment (a copy of the system, a fake Paystack, console channels, seeded customers, settings the test changes), k6 in Docker, a smoke test, one customer's visit as a mix with thinking time and named routes, the lunch rush as a ramping arrival rate with thresholds and `dropped_iterations`, closed versus open models, and reading results with Prometheus. Added on 2026-12-10 as one of the missing Mama Put steps. Written against k6 1.x; not run yet (see the subject's live-run list).
