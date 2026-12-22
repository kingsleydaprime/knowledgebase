---
id: 4474f36a-6654-4cb5-bb9b-8733d7645abe
---

# Load Testing 1: k6 and the Lunch Rush

**Load testing means sending the system many requests at once, shaped like real traffic, and measuring how fast and how correctly it answers.**

## Before you start
<!-- bite: 662b9c43-5ec9-4ffb-8d73-ff15ebf22a97 -->

You should have:

1. CPU saturation and profiles from [[backend/frameworks/net-http/08-production/079-profiling|Profiling]], and Prometheus from [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]].
2. The gateway from [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]], since a load test goes through the same door as customers.

The ideas are taught in the core's [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]]; this lesson applies them to Mama Put with k6.

After this lesson you will be able to:

1. Name the kinds of load test and what each one is for.
2. Write k6 tests with an arrival rate, so they behave like a real crowd.
3. Prepare a safe place to load-test: a fake Paystack, seeded customers, and limits set for the test.
4. Write pass and fail as thresholds before running, and read the results with Prometheus.

## What load testing is
<!-- bite: 2fd586c6-7149-4511-afcc-3eb78e7fb018 -->

Mama is opening two more branches, and next month a radio presenter will mention Mama Put at 12 noon. Will the API cope with ten times today's lunch? Nobody knows, and "it was fine yesterday" is how systems fall over on their biggest day. So how do you find out before the customers do? **Load testing finds the failures that only happen when many people use the system together: a queue that builds, a pool that runs dry, a lock everyone waits for.** Ordinary tests send one request and check the answer. A load test asks what happens to the thousandth request when 999 others arrived in the same few seconds.

There are six common kinds. This lesson does the first two; [[backend/frameworks/net-http/08-production/081-load-testing-2|Load Testing 2]] does the rest.

1. **Smoke**: one user for a minute. Does the test itself work, and does the system answer at all?
2. **Average load**: a normal busy period, like lunch. Is it fast enough on an ordinary day?
3. **Stress**: more than normal, in steps. What gives first, and how?
4. **Spike**: a sudden jump, like the radio mention. Does it recover?
5. **Breakpoint**: raise the load until it fails. Where is the limit?
6. **Soak**: normal load for hours. Does anything grow slowly until it breaks?

## Where we stopped
<!-- bite: c70e7991-dc21-4907-8d04-dc25f6f7d79b -->

Profiling made lunchtime quick again, and Observability 2 gave us RED graphs (rate, errors, duration), CPU saturation and alerts. But all of it watches traffic that already happened. Today's lunch peak is a few orders a minute. Nobody has ever seen Mama Put under ten times that.

## Think of it like this
<!-- bite: 0767e35a-ad9b-4480-afb4-3aac03cdb557 -->

Before opening a new branch, Mama doesn't wait for the first real lunch to find out the kitchen can't keep up. She invites thirty friends to come at noon on a Saturday, all at once, and orders like real customers would: some just look at the menu, some order, some ask "is my food ready?" every two minutes.

She writes down beforehand what counts as success: "everyone served within ten minutes, nobody given the wrong food". Then she watches where the queue forms. Is it the till, the pot, or the one person wrapping?

**Where the picture stops working.** Mama's friends wait politely when the queue is long. Real customers don't: they keep arriving whether or not the last ones were served. Step 5's arrival rate is how the test copies that.

## Terms used in this lesson
<!-- bite: 2352b355-465c-46d5-8ec3-e819d10278e5 -->

1. **Virtual user (VU)**: This is one simulated customer in k6, running your test script again and again.
2. **Iteration**: This is one run of the script by a virtual user: here, one customer's visit.
3. **Closed model**: This is a test with a fixed number of users, each waiting for its answer before sending the next request.
4. **Open model**: This is a test where new visits arrive at a set rate, whether or not earlier ones have finished. Real customers are an open model.
5. **Threshold**: This is a pass or fail rule written into the test, such as "95% of menu requests under 300 ms".
6. **Percentile (p95)**: This is the time that 95% of requests were at or under. Observability 2 showed why it tells the truth where the average doesn't.

## Step 1: a safe place to test
<!-- bite: 45db0e4b-1ed7-407a-83c4-6c1f68c4511f -->

A load test is a lot of real requests. Before writing one, decide **where** they go, and what they must never touch.

1. **Never production.** A load test is a controlled attack on yourself. It goes to a copy of the system: the whole stack (API, worker, notifications, gateway, Postgres, both Redis, NATS) on a machine like production's.
2. **Never the real Paystack.** Thousands of checkout requests to Paystack's test API would be rude, rate-limited, and would measure Paystack's speed instead of ours. [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' client already takes its base URL as a constructor argument; the load environment's config points a new `PAYSTACK_BASE_URL` setting (default `https://api.paystack.co`) at a fake.
3. **Never real messages.** Notifications uses the console mailer and SMS from [[backend/frameworks/net-http/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], so 66,000 visits don't send real SMS.
4. **Your laptop's numbers are for comparing, not for promising.** When k6 and the whole system share one laptop, they fight for the same cores. Use laptop runs to compare one change against another; use a separate load machine to say "we handle 40 visits a second".

The fake Paystack, `load/fakes/paystack/main.go`, answers like Paystack after a realistic pause:

```go
// Command paystack is a fake Paystack for load tests: it answers
// POST /transaction/initialize after 300 ms, like the real thing.
package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"time"
)

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /transaction/initialize", func(w http.ResponseWriter, r *http.Request) {
		time.Sleep(300 * time.Millisecond) // Paystack takes a few hundred ms; so do we
		ref := fmt.Sprintf("fake-%d", time.Now().UnixNano())
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{
			"status":  true,
			"message": "Authorization URL created",
			"data": map[string]any{
				"authorization_url": "https://checkout.example/" + ref,
				"access_code":       ref,
				"reference":         ref,
			},
		})
	})
	log.Fatal(http.ListenAndServe(":4010", mux))
}
```

Run it with `go run ./load/fakes/paystack` inside the same module, so it always builds against the code under test.

## Step 2: test data and the test's own settings
<!-- bite: ca60a0b0-d1ec-40b6-8427-8c0c1ecdf648 -->

The test needs customers to log in as, and dishes that don't run out.

1. **Customers**: `load/seed/main.go` (a small program, like `cmd/`'s, run by hand) inserts 500 customers, `load-0001@mamaput.test` to `load-0500@mamaput.test`, all with the same password hash made once with [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-1|Authentication 1]]'s `Argon2` at [[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1]]' cheap test settings (`Memory: 64, Time: 1, Threads: 1`) — the settings live inside each PHC string, so login verification works unchanged, and seeding doesn't spend minutes hashing.
2. **Dishes**: the seed sets `portions_left = 1000000` on every dish. A test that sells out in the first minute measures the sold-out answer, not the order path.
3. **The kitchen limit** from [[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]] (30 plates waiting) was a constant, `const KitchenLimit = 30`. It becomes a field on the orders service, set from a new `KITCHEN_PLATE_LIMIT` config setting, default 30, which the load environment raises. We're measuring how many orders the **software** can take, across Mama's planned branches, not how fast one pot cooks.
4. **The rate limits** from [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]], now in the gateway ([[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]]), would stop a test that comes from one address after a burst. The gateway's general limiter becomes a `GENERAL_RATE_LIMIT` setting (burst per minute, default the production 60 burst + 1/s), which the load environment raises. Never change the login limit, though: the test logs in only once per customer (step 4), so it never needs to.

Write these down in `load/README.md`. A load result means nothing unless you know what it ran against.

## Step 3: k6, and a smoke test
<!-- bite: df56a60f-72e8-4ccc-b8bf-6d3a250ecbc6 -->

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
<!-- bite: 6d18fbf6-e9f8-4a26-9ecc-4fc1437b85d6 -->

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
3. **Each order gets a new idempotency key**, as the real app does for each new tap ([[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]).

The tokens come from `setup()`, which k6 runs once before the test: it logs in 50 of the seeded customers and hands their tokens to every virtual user. Logging in on every visit would make the test mostly measure argon2 (Load Testing 2 does that on purpose).

## Step 5: the lunch rush, as an arrival rate
<!-- bite: 790d200d-4e6a-4b3e-8b87-613af0a134c7 -->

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
<!-- bite: 95e590c0-57da-412f-9b7b-984fef84ff39 -->

The shape the test sends, and the arithmetic behind its totals.

![The lunch-rush test: visits a second rise from 0 to 40 over 10 minutes, stay at 40 for 20 minutes, and fall to 0 over 5; 66,000 visits in all, and at the peak 10 orders a second](../../../images/nh-lunch-shape.svg)

The ramps are triangles: (0 + 40) / 2 × 600 s = 12,000 visits up, 40 × 1,200 s = 48,000 across the top, and 6,000 down: 66,000 in all.

## Step 6: why an arrival rate, not a number of users
<!-- bite: 4354789a-1648-4bc1-87f5-f953873e9d22 -->

The easy way to write a load test is "100 users, each looping as fast as they can". That's the **closed model**, and it lies in a particular way: when the server slows down, each user waits longer for its answer, so it sends fewer requests. The test backs off at exactly the moment the server is struggling.

![Ten looping users (closed model) send 40 requests a second while answers take 250 ms, but only 5 a second when answers take 2 s, so the test eases off just when the server struggles; an arrival rate (open model) keeps sending 40 a second, like real customers who don't know the server is slow](../../../images/nh-open-closed.svg)

The closed model's report would say "5 requests a second, all answered", and look fine. Real customers on their phones don't know the server is slow. They keep arriving, 40 a second, and a queue builds. The arrival rate (`ramping-arrival-rate`, `constant-arrival-rate`) keeps arriving, so the queue shows up in the test, where you want to see it.

## Step 7: reading the results
<!-- bite: d7ced609-ddf5-4fc3-a685-285e725da1d7 -->

When the test ends, k6 prints a summary: each threshold with ✓ or ✗, and every metric's percentiles, per `name` tag. A run is a **pass** only if every threshold passed. k6 exits with a non-zero code when one fails, so a script or CI can tell.

But the summary only says what the customers saw. **Why** is in Prometheus, during the run. Watch, side by side:

1. Observability 2's **RED** graphs, per route;
2. **CPU saturation** (Profiling): if `rate(process_cpu_seconds_total)` pins at a whole core, our Go is the bottleneck;
3. the **pool**: the gauges from Observability 2 (`pool.Stat()`'s acquired connections against `MaxConns`, and empty acquires). If requests wait for a Postgres connection, the 10 connections from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] are the bottleneck;
4. **Postgres**: `pg_stat_activity` for active queries, and slow queries;
5. the **outbox backlog** from Observability 2: if `mamaput_outbox_oldest_unpublished_seconds` climbs, the relay can't keep up with the orders.

Then write it down in `load/RESULTS.md`: the date, the commit, where it ran, the settings changed for the test, each threshold's number, and one sentence on what was busiest. Next month's run is only useful if you can compare it with this one.

## The Go in this lesson
<!-- bite: 56bb77fe-e902-4ea7-a345-2370c18c63b6 -->

k6 tests here are JavaScript, so the Go is only in the fakes and the settings. Three things to notice:

1. **`time.Sleep` in the fake Paystack**: the fake runs on its own goroutine per request, so 300 ms of sleep per call costs no goroutine anything but the wait — exactly the shape of the real API, and of our own handlers waiting on it.
2. **`http.NewServeMux` with `"POST /transaction/initialize"`**: the method pattern from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]], here making sure only a checkout is answered.
3. **`const KitchenLimit` becomes a field**: a constant can be read anywhere; an injected limit is set once, in `run`, from config — the composition-root rule from [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]].

## Your project so far
<!-- bite: a6a7e680-3ce0-4e6a-b8b3-767e91ecf99e -->

```text
mama-put/
├── load/                                ← NEW: everything for load tests
│   ├── README.md                        ← where tests run, and the settings they change
│   ├── RESULTS.md                       ← one entry per real run
│   ├── seed/main.go                     ← 500 customers (one cheap hash), endless portions
│   ├── fakes/paystack/main.go           ← answers /transaction/initialize after 300 ms
│   ├── lib/visit.js                     ← one customer's visit: menu, dish, 1 in 4 orders and pays
│   ├── smoke.js
│   └── lunch-rush.js                    ← 0 → 40 visits/s, 20 minutes at 40, with thresholds
├── cmd/gateway                        ← GENERAL_RATE_LIMIT setting
└── internal/
    ├── config                       ← PAYSTACK_BASE_URL, KITCHEN_PLATE_LIMIT
    └── orders/                      ← KitchenLimit is now a field, set from config
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: da749a2d-5908-42a3-9048-3ca136d0f9dd -->

1. **Testing against production, or the real Paystack.** Use a copy of the system and a fake.
2. **A fixed number of looping users.** It sends less when the server slows. Use an arrival rate.
3. **One route, no thinking time.** Real traffic is a mix with pauses. Write the visit.
4. **Deciding afterwards what "good" was.** Thresholds go in the test before the first run.
5. **Ignoring `dropped_iterations`.** If k6 couldn't keep up, the server wasn't really tested.
6. **Promising capacity from a laptop run.** k6 and the system share cores; compare changes with it, don't promise with it.

## Check your understanding
<!-- bite: 6f7540dd-8401-48c7-b4f2-a69c003d6f0b -->

Try each one before you open the answer.

1. <!-- q: mcq id="084c9454" -->
   A closed-model test runs 20 virtual users, each sending a request as soon as it gets the last answer. When answers take 100 ms, how many requests a second does it send? And when they take 4 s?

   - [x] 200 a second, then 5 a second
   - [ ] 20 a second both times
   - [ ] 200 a second both times
   - [ ] 5 a second, then 200 a second

   <details><summary>Answer</summary>

   20 / 0.1 = 200 a second when answers are fast, and 20 / 4 = 5 a second when they're slow. The test sends less exactly when the server is struggling, which is why real-crowd tests use an arrival rate.

   </details>

2. <!-- q: mcq id="587cbcd1" -->
   An arrival-rate test starts 30 visits a second, and each visit lasts about 20 seconds. About how many virtual users must k6 have?

   - [x] About 600
   - [ ] 30
   - [ ] 50
   - [ ] 20

   <details><summary>Answer</summary>

   About 30 × 20 = 600 visits are in progress at once, and each needs a virtual user. With fewer, k6 can't start visits on time and counts them as `dropped_iterations`.

   </details>

3. <!-- q: open id="a93189f8" -->
   A ramping-arrival-rate test goes from 0 to 60 visits a second over 5 minutes, stays at 60 for 10 minutes, then falls to 0 over 5 minutes. How many visits does it send in total?

   <details><summary>Answer</summary>

   The ramps are triangles: half of 60 × 300 s = 9,000 up, and the same 9,000 down. The flat part is 60 × 600 s = 36,000. Total: 9,000 + 36,000 + 9,000 = 54,000 visits.

   </details>

4. <!-- q: mcq id="9f4a7006" -->
   A lunch-rush run ends. Every latency threshold passed, but `dropped_iterations` is 4,200. What does that tell you?

   - [x] k6 couldn't start visits on time, so the system wasn't really sent the planned load
   - [ ] 4,200 requests failed on the server
   - [ ] The system dropped 4,200 orders
   - [ ] The test passed with room to spare

   <details><summary>Answer</summary>

   k6 ran out of virtual users (or CPU), so 4,200 visits never started. The latencies look good partly because the server got less traffic than planned. Give k6 more VUs or a bigger machine and run again.

   </details>

5. <!-- q: open id="0fc7b4d4" -->
   Why does the load environment point `PAYSTACK_BASE_URL` at a fake, instead of using Paystack's test keys?

   <details><summary>Answer</summary>

   Thousands of checkout requests would hit Paystack's rate limits, be rude to a partner, and measure Paystack's speed instead of ours. The fake answers like Paystack after a realistic 300 ms, so the test measures Mama Put and stays under our control.

   </details>

## Practice
<!-- bite: 9ecd410a-98f6-491e-b0c2-d9c334d54107 -->

1. Add `PAYSTACK_BASE_URL` and `KITCHEN_PLATE_LIMIT` to the config, `GENERAL_RATE_LIMIT` to the gateway, and turn `KitchenLimit` into a field.
2. Write the seed program, the fake Paystack, `smoke.js` and `lunch-rush.js`.
3. Run the smoke test until it's clean, then the lunch rush (on a separate machine if you have one), with Prometheus open.
4. Write the first entry in `load/RESULTS.md`.

**Done when** the smoke test passes with every check at 100%; the lunch rush finishes with `dropped_iterations` at 0 and every threshold reported; `RESULTS.md` records the commit, the environment, each threshold's number, and which of CPU saturation, pool waiting, Postgres or the outbox was busiest; and nothing in the run reached the real Paystack.

## Before moving on
<!-- bite: 700dc1c4-b7e1-4bb5-be79-0d90fb67dafd -->

Mama Put has a load test that behaves like a lunch crowd, with pass and fail written down first, and a record of the result. On a good day at 40 visits a second, you know whether the system keeps up, and which part is working hardest.

But a radio mention isn't a good day. What happens at 80 visits a second, or 200? Does the system slow down gently, or fall off a cliff? What if everyone arrives in the same minute? And what grows slowly over a long afternoon until something gives?

**Next:** [[backend/frameworks/net-http/08-production/081-load-testing-2|Load Testing 2: Stress, Spikes, Soaks and WebSockets]]. Find the limit, survive the spike, and run long enough to see what leaks.

## Related
<!-- bite: e22045b3-824e-4512-bff1-306a5ebca3c4 -->

- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load Testing 1]] in the core: a load generator built by hand, and closed versus open
- [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]]: the graphs to watch while a test runs
- [[backend/frameworks/net-http/08-production/079-profiling|Previous: Profiling]]
- [[backend/frameworks/express/08-production/079-load-testing-1|The same lesson in Express]] — k6, fake Paystack in TypeScript, and the closed-model trap

## About this lesson
<!-- bite: 64f6d2d7-ba0b-42e2-96e6-656afd520955 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 80, part 1 of 2 on load testing, in [[backend/frameworks/net-http/index|net/http]]. Covers the six kinds of load test, a safe environment (a copy of the system, a fake Paystack in Go, console channels, seeded customers, settings the test changes), k6 in Docker, a smoke test, one customer's visit as a mix with thinking time and named routes, the lunch rush as a ramping arrival rate with thresholds and `dropped_iterations`, closed versus open models, and reading results with Prometheus. Written against k6 1.x; not run yet, so the thresholds are the targets to check against, not results.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/08-production/079-load-testing-1|Load Testing 1 in Express]], with the fake Paystack and the seed written in Go.
