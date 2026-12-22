---
id: 580b8a14-cfc5-4ad7-834a-8e32f0ec4aeb
---

# SLOs and Chaos 2: Breaking Things on Purpose

**Chaos testing means making a dependency slow, flaky or dead on purpose, in a controlled way, while you measure what customers would see.**

## Before you start
<!-- bite: 3df107da-bd7c-4383-b46b-15d89bbc17e3 -->

You should have:

1. The SLOs, burn rates and budget from [[backend/frameworks/net-http/08-production/082-slos-and-chaos-1|SLOs and Chaos 1]].
2. The lunch rush from [[backend/frameworks/net-http/08-production/080-load-testing-1|Load Testing 1]].
3. The defences from [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2]] and [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]].

The idea is taught in the core's [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]]; this lesson applies it to Mama Put.

After this lesson you will be able to:

1. Plan a chaos experiment: hypothesis, steady state, what to break, and when to stop.
2. Put Toxiproxy between the API and its dependencies, and add latency, hangs and cuts on command.
3. Run four experiments against Mama Put under load, and read the results in SLO terms.
4. Turn each finding into a fix, and make the experiments a habit.

## What chaos testing is
<!-- bite: cce416e5-0925-44a4-bcea-cc312fe08dbf -->

Calling Other Services Safely 1–3 gave Mama Put deadlines, retries, a circuit breaker for the notifications service and a cache that falls back to Postgres. Every one of those defences was written, reviewed and tested with a fake that fails on cue. None has ever been seen working against a real slow database or a real hanging connection, under a real lunch rush. Do they hold? **Chaos testing finds out whether the defences you think you have actually work, before a real outage finds out for you.** It isn't random destruction. Each experiment starts with a written guess about what will happen, and the interesting result is the one where the guess was wrong.

This is part 2 of 2. [[backend/frameworks/net-http/08-production/082-slos-and-chaos-1|SLOs and Chaos 1]] set the targets. This part uses them as the measure of whether the system coped.

## Where we stopped
<!-- bite: dc83dce2-a77d-43cc-92a1-4682485e9274 -->

Part 1 gave Mama Put three SLIs (placing an order, seeing the menu, payments settling), burn-rate alerts, and a budget. The budget says there's room to spend some of it on learning. The load tests can produce a lunch rush on demand. What's missing is a way to make Postgres slow, or Redis hang, while that lunch rush runs.

## Think of it like this
<!-- bite: 1fb980e5-7b69-431e-8ebd-6c03c10dae43 -->

A fire drill. Nobody sets the building on fire. But once a year the alarm goes off on purpose, everyone leaves, and someone times it and notes the door that was locked and the stairwell full of boxes. The day of a real fire is the worst day to discover the fire door doesn't open.

A good drill has rules: it's announced to the people in charge, it happens at a planned time, someone can stop it if a real emergency starts, and afterwards the locked door gets fixed.

**Where the picture stops working.** A fire drill tests people. Chaos experiments mostly test software, which can be drilled every week, at lunchtime load, in a copy of the building.

## Terms used in this lesson
<!-- bite: ffe28c01-4f39-475d-8108-e65f309901a7 -->

1. **Steady state**: This is what "normal" looks like, in numbers: the SLIs and their usual values during the lunch rush.
2. **Hypothesis**: This is the written guess before an experiment: "with X broken, the SLIs stay within Y, because of defence Z".
3. **Blast radius**: This is how much of the system, and how many customers, an experiment can affect.
4. **Toxic**: This is one kind of trouble Toxiproxy adds to a connection: latency, a hang (no data passes), a slow trickle, or a reset.
5. **Game day**: This is a planned session where the team runs experiments together and practises the runbooks.

## Step 1: rules before anything breaks
<!-- bite: 9799abb5-3c27-4433-921b-c4bafd3940e5 -->

Write the rules in `chaos/README.md`, and keep to them:

1. **Staging first, always.** Experiments run against the load-test environment from Load Testing 1, a full copy of the system, under the lunch-rush load. Production experiments come much later, if ever, and only with a tiny blast radius.
2. **One thing at a time.** One toxic, one dependency. Two at once and you can't tell which caused what.
3. **Hypothesis first, in writing.** Afterwards, compare with what happened. A result you didn't predict is a finding.
4. **A way to stop.** Every experiment removes its toxic in a `defer`, and can be stopped with one command (`go run ./chaos stop`), which removes every toxic.
5. **Everything is written up**, in `chaos/FINDINGS.md`: what was broken, what was expected, what happened in SLO terms, and what will change.

## Step 2: Toxiproxy
<!-- bite: 242e8b9b-2036-4a02-a3a0-3faf05cd2bde -->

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

(Pin a version tag in real use.) Then the load environment's API config points at the proxies instead of the real services: `DATABASE_URL=postgres://...@localhost:25432/mama_put`, `CACHE_REDIS_URL=redis://localhost:26379`, `PAYSTACK_BASE_URL=http://localhost:24010`. Nothing else changes; the API doesn't know. Only the *cache* Redis is proxied — the queue Redis and NATS keep their own, unbroken paths, so the experiment breaks one thing at a time.

## Seeing where Toxiproxy sits
<!-- bite: 63bbe2ec-6665-405e-8123-39626dc328d3 -->

Between the API and each of its dependencies, controlled from the side.

![Toxiproxy sits between the API and what it depends on: the API reaches Postgres at localhost:25432, the cache Redis at localhost:26379 and the fake Paystack at localhost:24010; a chaos script adds a toxic, latency, timeout or cut, through Toxiproxy's own API on 8474, while k6 sends the lunch rush](../../../images/nh-toxiproxy.svg)

## Step 3: the experiment runner
<!-- bite: 53e2806c-ee91-48db-b22d-a16d39f39c90 -->

Toxiproxy has an HTTP API on port 8474. `chaos/` is a small Go program in the same module — `go run ./chaos <experiment>` — and `chaos/toxi.go` wraps the three calls we need:

```go
type Toxic struct {
	Name       string         `json:"name"`
	Type       string         `json:"type"`
	Attributes map[string]any `json:"attributes"`
}

func addToxic(ctx context.Context, proxy, name, typ string, attrs map[string]any) error {
	body, _ := json.Marshal(map[string]any{
		"name": name, "type": typ, "stream": "downstream", "toxicity": 1, "attributes": attrs,
	})
	req, err := http.NewRequestWithContext(ctx, http.MethodPost,
		toxiURL+"/proxies/"+proxy+"/toxics", bytes.NewReader(body))
	if err != nil {
		return err
	}
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK && resp.StatusCode != http.StatusCreated {
		b, _ := io.ReadAll(resp.Body)
		return fmt.Errorf("toxiproxy: %s: %s", resp.Status, b)
	}
	return nil
}

func removeToxic(ctx context.Context, proxy, name string) error { /* DELETE .../toxics/{name} */ }
func setEnabled(ctx context.Context, proxy string, on bool) error { /* POST .../proxies/{name} {enabled} */ }
func removeAll(ctx context.Context) error { /* GET /proxies, DELETE every toxic on each, for `chaos stop` */ }
```

And `chaos/run.go` runs one experiment the same way every time, while the lunch rush runs at a steady 40 visits a second (`constant-arrival-rate`):

```go
type Experiment struct {
	Name, Hypothesis string
	Inject, Undo     func(context.Context) error
}

func run(ctx context.Context, e Experiment) error {
	fmt.Printf("%s\nhypothesis: %s\n", e.Name, e.Hypothesis)
	before, err := slis(ctx, "5m") // steady state, from Prometheus's HTTP API
	if err != nil {
		return err
	}
	defer e.Undo(context.WithoutCancel(ctx)) // always, even on Ctrl+C or an error
	if err := e.Inject(ctx); err != nil {
		return err
	}
	time.Sleep(10 * time.Minute) // 10 minutes broken
	during, _ := slis(ctx, "10m")
	fmt.Println("during", during)
	e.Undo(ctx)
	time.Sleep(5 * time.Minute)
	after, _ := slis(ctx, "5m")
	fmt.Println("before", before, "after", after)
	return nil
}
```

`slis()` asks Prometheus (`GET /api/v1/query`) for part 1's recording rules: the error ratio and burn rate of each SLI over the window. So every experiment is reported in the same words as an incident: **how much budget would this have cost?**

## Step 4: experiment 1, Paystack hangs
<!-- bite: 30bb9835-ed7a-4685-88d2-6fb15ce3cea7 -->

**Hypothesis**: "With Paystack answering after 5 seconds, a breaker opens and checkout answers `payment-provider-unreachable` quickly. Orders themselves are unaffected."

```go
Inject: func(ctx context.Context) error {
	return addToxic(ctx, "paystack", "slow", "latency", map[string]any{"latency": 5000})
},
Undo: func(ctx context.Context) error { return removeToxic(ctx, "paystack", "slow") },
```

**What happens**: there is no breaker to open. [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' client waits up to its 10-second `http.Client` timeout, and Paystack answers in 5. Every call succeeds, slowly. The breaker from [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2]] guards notifications' gRPC calls, not Paystack. So every checkout takes over 5 seconds, every one is "bad" for the order SLI (over 800 ms), and since one in two order-SLI requests is a checkout, about half the SLI is bad: a burn rate around 0.5 ÷ 0.005 = 100. The fast-burn alert fires in minutes. The defence was missing where it mattered.

**The finding**: slow is worse than down (Calling Other Services Safely 2's own lesson), and two things were missing: a deadline matched to Paystack's normal speed, and a breaker counting timeouts. Paystack normally answers in well under a second.

**The fix**: in the Paystack client, each call (`Initialize` and `Verify`) runs under a **2-second** context deadline, inside the same `resilience.NewBreaker` from Calling Other Services Safely 2 — with an `IsSuccessful` that counts our `errUpstream` wrapping a timeout as unwell:

```go
ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
defer cancel()
res, err := p.breaker.Execute(func() (*Initialized, error) {
	return p.initialize(ctx, in) // the existing call, unchanged inside
})
```

Run it again: the first few checkouts wait 2 seconds, the breaker opens after 5 timeouts, and from then on checkout answers `502 payment-provider-unreachable` at once (the existing `errUpstream` code). The SLI is still burning (a customer who can't pay can't order), but the answer is fast and honest, the API isn't holding thousands of goroutines parked on Paystack, and the breaker's half-open probe notices the moment Paystack recovers.

## Step 5: experiment 2, a slow database
<!-- bite: 08c4f6f5-072e-4f6c-938c-2b120ef08b1e -->

**Hypothesis**: "With 200 ms added to every Postgres round trip, orders slow down but stay within 800 ms at lunch."

```go
Inject: func(ctx context.Context) error {
	return addToxic(ctx, "postgres", "slow", "latency", map[string]any{"latency": 200})
},
```

**What happens**: the lunch rush falls over. Not slowly: the order latency climbs and keeps climbing for the whole ten minutes. The arithmetic shows why:

![Each order makes 5 trips to Postgres while holding one of 10 pool connections; with 10 ms a trip the pool can do 200 orders a second; with 100 ms added, 18.2; with 200 ms added, 9.52, below the lunch rush's 10, so orders queue without limit](../../../images/nh-chaos-pool.svg)

Placing an order makes 5 round trips while holding a pool connection (`BEGIN`, the stock update, the insert, the outbox row, `COMMIT`). At 10 ms each, a connection is held 50 ms, so 10 connections do 200 orders a second: plenty. At 210 ms each, it's held 1.05 seconds, and 10 connections do 9.52 a second. The lunch rush sends 10. That's Load Testing 2's cliff, reached from the other side: the capacity fell below the load. And a pgxpool `Query` waiting for a free connection waits on the request's context — which, until the server's write timeout, is a long time. The queue grows until clients give up.

At +100 ms the pool still keeps up (18.2 a second), so the hypothesis was right about small slowdowns and wrong about big ones. A database 200 ms away isn't fanciful: it's what you get if the database is in Europe and the API in Lagos.

**The fixes**:

1. A **2-second deadline on the place/pay operations**: the service wraps its context (`context.WithTimeout(ctx, 2*time.Second)`) before it touches the pool, so a request that can't get a connection in 2 seconds fails with Load Testing 2's fast `503 too-busy` instead of queueing — the context makes pgxpool stop waiting. (Load Testing 2's shedding, for the pool.)
2. **Fewer round trips** on the busiest path: the stock update, the order insert and the outbox row become one statement with CTEs (`WITH taken AS (UPDATE ... RETURNING ...), placed AS (INSERT ... ) INSERT INTO outbox ...`), inside the transaction. Two round trips instead of five lifts the +200 ms capacity from 9.52 to about 24 orders a second.
3. A ticket alert on the pool gauge from Observability 2 being pinned at `MaxConns` for 5 minutes: the cause behind this kind of burn.

## Step 6: experiment 3, the cache, two ways
<!-- bite: f49b01c1-18d7-45ac-8260-521a9ba0a0c2 -->

**Hypothesis**: "With the cache Redis gone, the menu is served from Postgres ([[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]]' fallback), and stays under 300 ms."

There are two very different ways for Redis to be "gone", and this experiment runs both:

```go
// 3a: refused. Connections are rejected at once, like a crashed server.
Inject: func(ctx context.Context) error { return setEnabled(ctx, "cache-redis", false) },
// 3b: hanging. Connections stay open but no data comes back, like a network fault.
Inject: func(ctx context.Context) error {
	return addToxic(ctx, "cache-redis", "hang", "timeout", map[string]any{"timeout": 0})
},
```

**What happens**:

1. **Refused**: exactly as hoped. go-redis fails its dial at once, `GetOrLoad` falls through to Postgres, and the menu answers in about 20 ms. The SLI doesn't move.
2. **Hanging**: every menu request waits for Caching 1's **200 ms** read timeout before falling through. The menu's p95 goes from about 5 ms to about 230 ms. Still under 300, so the SLI survives, but only just: any other slowness on top of it and the menu misses its target. And every one of those 200 ms waits is a goroutine held, waiting.

**The finding**: a fallback that runs **after** a timeout makes every request pay the timeout. **The fix**: wrap the cache's Redis calls in Calling Other Services Safely 2's breaker, inside `cache.New` (the same `resilience.NewBreaker`, constructed once and shared). After 5 timeouts it opens, and for 15 seconds `GetOrLoad` skips Redis entirely and goes straight to Postgres. With the breaker, a hanging Redis costs a few hundred slow requests, not ten minutes of them.

## Step 7: experiment 4, notifications stops
<!-- bite: ee901e7b-40ae-45e9-aa15-e7ab6d1bca9b -->

**Hypothesis**: "With notifications stopped for 5 minutes, no SLI moves; receipts arrive late, not never."

This one needs no proxy: stop the notifications process (Ctrl+C in its terminal, or `docker compose stop notifications`) to inject, and start it again to undo.

**What happens**: just that, which is the good news. The API keeps writing events to the outbox, the relay keeps putting them on the `ORDERS` stream, and they wait there for notifications' durable consumer:

![Notifications stopped for 5 minutes at 2 order events a second: 600 events wait in the stream, nothing is lost, and when it comes back it handles 50 a second while 2 more arrive, so it catches up in 12.5 s; receipts arrive late, not never](../../../images/nh-chaos-backlog.svg)

That's [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]' whole reason for events and the outbox, seen working: one service down, the others don't notice.

**The finding** is about watching, not about the code: **no alert fired**. `mamaput_outbox_oldest_unpublished_seconds` stayed at zero (the relay was fine; it's the consumer that stopped), and nothing measured how far behind the `notifications` consumer was. If notifications had stayed down all afternoon, the first sign would have been customers asking where their receipts were.

**The fix**: a gauge in the worker, `mamaput_consumer_pending{consumer}`, set every 15 seconds from JetStream's `ConsumerInfo("ORDERS", "notifications")` (`NumPending` — messages waiting to be delivered), and a ticket alert when any consumer is more than 500 events behind for 10 minutes.

## Step 8: making it a habit
<!-- bite: c6026ad9-212f-4821-b841-2d79b1224462 -->

Four experiments found three real problems that every review had missed. That's typical, and it's why experiments aren't a one-off:

1. **Keep them as code**: `go run ./chaos paystack-slow`, `db-slow`, `cache-refused`, `cache-hang`, `notifications-down`. Each is an `Experiment` value in `chaos/experiments.go`.
2. **Run one before every big release**, and all of them after any change to a defence (a timeout, a breaker setting, a pool size).
3. **A game day each quarter**: the team runs them together in staging, and whoever is on call practises the runbook for each alert that fires. Time how long it took to notice and to explain.
4. **Add experiments when incidents teach you something.** Every real outage is a hypothesis you didn't think to test.

## The Go in this lesson
<!-- bite: 9b107441-14a9-4d2d-ab77-3701286ecac8 -->

1. **`context.WithoutCancel(ctx)` in the `defer`**: the run's context is cancelled by the time a failed experiment unwinds; the undo still has to reach Toxiproxy. ([[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]' trick.)
2. **`http.NewRequestWithContext` and one shared `http.Client`**: the chaos program's own calls to Toxiproxy and Prometheus get deadlines too — a hung experiment runner is still a hung experiment.
3. **`defer cancel()` on every `WithTimeout`**: the 2-second Paystack deadline and the 2-second pool deadline both release their timers and contexts when the call returns, so a fast call doesn't leave a ticking context behind.
4. **`ConsumerInfo`'s `NumPending`**: JetStream counts what waits for this consumer; that one field is the gauge.

## Your project so far
<!-- bite: 4a9c4e56-fae7-4db0-90bc-b2a1bbac8c6e -->

```text
mama-put/
├── chaos/                               ← NEW
│   ├── README.md                        ← the rules: staging, one thing at a time, hypothesis first
│   ├── FINDINGS.md                      ← the four experiments and their findings
│   ├── toxiproxy.json                   ← postgres, cache-redis and paystack proxies
│   ├── toxi.go · run.go · main.go       ← Toxiproxy's API, the runner, the subcommands (go run ./chaos …)
│   └── experiments.go                   ← paystack-slow, db-slow, cache-refused, cache-hang, notifications-down
├── deploy/alerts.yml                    ← pool-pinned and consumer-pending tickets
└── internal/
    ├── payments/paystack.go             ← 2 s deadline per call; a breaker counting timeouts
    ├── orders/                          ← 2 s operation deadline → ErrTooBusy; placing an order in two round trips
    ├── cache/                           ← a breaker around the cache Redis
    └── worker/main.go                   ← consumer pending gauge from ConsumerInfo
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ab2ada9c-13ec-48a4-97ad-047a6bc93f94 -->

1. **Breaking things without a hypothesis.** Then nothing can surprise you, and nothing is learned.
2. **Testing only "down".** Refused connections are the easy case. Hangs and slowness are where defences fail.
3. **A breaker that only counts errors.** If a slow call succeeds, the breaker never opens. Deadlines turn slowness into failures it can count.
4. **Only watching what the experiment broke.** Check that the right alert fired. An outage nobody is told about is a finding.
5. **A toxic left behind.** Remove it in `defer`, and have one command that removes them all.

## Check your understanding
<!-- bite: 114ab6fa-e3a4-436d-8bc3-919aecc6d6fb -->

Try each one before you open the answer.

1. <!-- q: mcq id="43d74c71" -->
   A client calls a partner with a 10-second timeout and a breaker that opens after 5 failures. The partner starts answering every call successfully, after 6 seconds. What does the breaker do?

   - [x] Nothing: no call fails, so it stays closed while every call takes 6 s
   - [ ] It opens after 5 calls
   - [ ] It goes half-open
   - [ ] It opens after 10 seconds

   <details><summary>Answer</summary>

   It stays closed. A breaker counts failures, and a 6-second success inside a 10-second timeout isn't one. A deadline close to the partner's normal speed turns the slowness into timeouts the breaker can count.

   </details>

2. <!-- q: mcq id="0296b4c1" -->
   Each order holds a pool connection for 4 database round trips. The pool has 20 connections. With 50 ms added to every round trip (from 5 ms to 55 ms), how many orders a second can the pool do?

   - [x] About 91
   - [ ] About 364
   - [ ] About 1,000
   - [ ] About 20

   <details><summary>Answer</summary>

   Each order holds a connection for 4 × 55 ms = 220 ms. 20 connections ÷ 0.22 s ≈ 91 orders a second. (Before the slowdown: 4 × 5 = 20 ms each, so 1,000 a second.)

   </details>

3. <!-- q: open id="dfa3c650" -->
   The cache Redis is "down" in two experiments: once with connections refused, once with connections that stay open but never answer. Caching 1's read timeout is 200 ms. Why does the second one slow the menu and the first doesn't?

   <details><summary>Answer</summary>

   A refused connection fails at once, so `GetOrLoad` falls through to Postgres immediately. A hanging connection fails only when the 200 ms timeout runs out, so every menu request waits 200 ms before falling through. A breaker around the cache fixes it: after a few timeouts it skips Redis for a while.

   </details>

4. <!-- q: mcq id="42cc5405" -->
   A consumer is stopped for 8 minutes while 3 events a second arrive. When it restarts it handles 40 a second. How long until it has caught up?

   - [x] About 39 s
   - [ ] 36 s
   - [ ] 12 s
   - [ ] 8 minutes

   <details><summary>Answer</summary>

   3 × 480 s = 1,440 events wait. It clears 40 − 3 = 37 a second of backlog, so 1,440 ÷ 37 ≈ 39 s.

   </details>

5. <!-- q: open id="c4a8d5c3" -->
   Experiment 4 stopped notifications for 5 minutes, no SLI moved, and receipts all arrived. Why is it still written up as a finding?

   <details><summary>Answer</summary>

   Because no alert fired. The outbox gauge watches the relay, not the consumer, and nothing measured how far behind notifications' consumer was (`NumPending`). Had it stayed down all afternoon, customers would have noticed before the team. The fix is a consumer-pending gauge and a ticket alert.

   </details>

## Practice
<!-- bite: 845493e5-7569-4e51-a771-7791fa6dba51 -->

1. Start Toxiproxy with the three proxies, point the load environment's API at them, and check the lunch rush still passes with no toxics.
2. Write `chaos/toxi.go`, `run.go`, `main.go` and the five experiments, with `go run ./chaos stop`.
3. Run each experiment, write the hypothesis and the result in `FINDINGS.md` in SLO terms, then make the fixes and run each one again.

**Done when** each experiment has a before-and-after entry in `FINDINGS.md`; after the fixes, Paystack at 5 s gives fast 502s once the breaker opens, the hanging cache costs seconds rather than the whole experiment, the +200 ms database refuses quickly instead of queueing, and stopping notifications fires the consumer-pending ticket within 10 minutes; and `go run ./chaos stop` leaves no toxics behind.

## Before moving on
<!-- bite: 301c23b5-6f69-4476-9b11-8ff03725e8e7 -->

The defences have now been seen working, and three that didn't quite work have been fixed: a deadline too generous (and no breaker at all) for Paystack, a pool with no wait limit, and a fallback that paid a timeout on every request. Each fix came from a written guess that turned out wrong.

These were failures of the machinery. But your list from the start of this subject had other failures in it, the ones **customers** cause: signing up twice with the same email, five wrong passwords in a row, asking for three reset links and clicking the oldest, logging out and pressing back. Mama Put doesn't even have password reset yet. Which of those does it survive?

**Next:** [[backend/frameworks/net-http/08-production/084-breaking-it-on-purpose-1|Breaking It on Purpose 1: Accounts and Sessions]]. Your scenarios as tests, starting with accounts, and the password reset and session ending they need.

## Related
<!-- bite: da0b1133-2eaa-44ca-aee1-fa2014f24108 -->

- [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]] in the core: a chaos proxy, timeouts, retries and a breaker, measured
- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience Patterns]]: timeouts, retries, breakers and bulkheads as patterns
- [[backend/frameworks/net-http/08-production/082-slos-and-chaos-1|Previous: SLOs and Chaos 1]]
- [[backend/frameworks/express/08-production/082-slos-and-chaos-2|The same lesson in Express]] — ioredis and `pg.Pool`, where Go has go-redis and pgxpool

## About this lesson
<!-- bite: d39d8b52-95c2-4c58-83e9-e8b30c2ac9c0 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 83, part 2 of 2 on SLOs and chaos, in [[backend/frameworks/net-http/index|net/http]]. Covers rules for experiments (staging, one change, hypothesis, a way to stop, write-ups), Toxiproxy proxies and its HTTP API from a Go runner, an experiment runner that reports in SLO terms, four experiments (Paystack slow, Postgres +200 ms, cache Redis refused and hanging, notifications stopped) with their findings and fixes (a 2-second Paystack deadline inside a gobreaker whose timeouts count as failures, a context deadline bounding the pool wait and fewer round trips, a breaker around the cache, a JetStream consumer-pending gauge), and making experiments a habit with game days. Written against Toxiproxy 2; not run yet, so each "what happens" is the predicted result, to be checked against the real run.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/08-production/082-slos-and-chaos-2|SLOs and Chaos 2 in Express]], with a Go chaos program in place of the TypeScript runner and context deadlines in place of `connectionTimeoutMillis`.
