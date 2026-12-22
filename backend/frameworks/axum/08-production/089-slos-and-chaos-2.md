---
id: 6502dcd0-7276-4966-b3fe-ab773abf5a2d
---

# SLOs and Chaos 2: Breaking Things on Purpose

**Chaos testing means making a dependency slow, flaky or dead on purpose, in a controlled way, while you measure what customers would see.**

## Before you start
<!-- bite: 147e7a4f-51be-4c03-b78c-5c57b892163e -->

You should have the SLOs, burn rates and budget from [[backend/frameworks/axum/08-production/088-slos-and-chaos-1|SLOs and Chaos 1]], the lunch rush from [[backend/frameworks/axum/08-production/086-load-testing-1|Load Testing 1]], and the defences from [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Calling Other Services Safely 2]] and [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching 1]].

The idea is taught in the core's [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]]; this lesson applies it to Mama Put.

After this lesson you will be able to:

1. Plan a chaos experiment: hypothesis, steady state, what to break, and when to stop.
2. Put Toxiproxy between the API and its dependencies, and add latency, hangs and cuts on command.
3. Run four experiments against Mama Put under load, and read the results in SLO terms.
4. Turn each finding into a fix, and make the experiments a habit.

## What chaos testing is
<!-- bite: 18c64d0f-953b-49f6-bc81-90a3d71494c0 -->

Calling Other Services Safely 1–3 gave Mama Put deadlines, retries, a circuit breaker for the API calls notifications makes, and a cache that falls back to Postgres. Every one of those defences was written, reviewed and tested with a fake that fails on cue. None has ever been seen working against a real slow database or a real hanging connection, under a real lunch rush. Do they hold? **Chaos testing finds out whether the defences you think you have actually work, before a real outage finds out for you.** It isn't random destruction. Each experiment starts with a written guess about what will happen, and the interesting result is the one where the guess was wrong.

This is part 2 of 2. [[backend/frameworks/axum/08-production/088-slos-and-chaos-1|Part 1]] set the targets. This part uses them as the measure of whether the system coped.

## Where we stopped
<!-- bite: 2005bf9f-6c6d-4a68-9c99-d6b4bdeac5da -->

Part 1 gave Mama Put three SLIs (placing an order, seeing the menu, payments settling), burn-rate alerts, and a budget. The budget says there's room to spend some of it on learning. The load tests can produce a lunch rush on demand. What's missing is a way to make Postgres slow, or Redis hang, while that lunch rush runs.

## Think of it like this
<!-- bite: c7de9ad9-a497-4cb2-af64-dd031ee28017 -->

A fire drill. Nobody sets the building on fire. But once a year the alarm goes off on purpose, everyone leaves, and someone times it and notes the door that was locked and the stairwell full of boxes. The day of a real fire is the worst day to discover the fire door doesn't open.

A good drill has rules: it's announced to the people in charge, it happens at a planned time, someone can stop it if a real emergency starts, and afterwards the locked door gets fixed.

**Where the picture stops working.** A fire drill tests people. Chaos experiments mostly test software, which can be drilled every week, at lunchtime load, in a copy of the building.

## Terms used in this lesson
<!-- bite: 0cdeeb67-7633-42c2-9259-c016d7b157f2 -->

1. **Steady state**: This is what "normal" looks like, in numbers: the SLIs and their usual values during the lunch rush.
2. **Hypothesis**: This is the written guess before an experiment: "with X broken, the SLIs stay within Y, because of defence Z".
3. **Blast radius**: This is how much of the system, and how many customers, an experiment can affect.
4. **Toxic**: This is one kind of trouble Toxiproxy adds to a connection: latency, a hang (no data passes), a slow trickle, or a reset.
5. **Game day**: This is a planned session where the team runs experiments together and practises the runbooks.

## Step 1: rules before anything breaks
<!-- bite: 7524419a-44ee-4bee-b639-5c93ba93f511 -->

Write the rules in `chaos/README.md`, and keep to them:

1. **Staging first, always.** Experiments run against the load-test environment from Load Testing 1, a full copy of the system, under the lunch-rush load. Production experiments come much later, if ever, and only with a tiny blast radius.
2. **One thing at a time.** One toxic, one dependency. Two at once and you can't tell which caused what.
3. **Hypothesis first, in writing.** Afterwards, compare with what happened. A result you didn't predict is a finding.
4. **A way to stop.** Every experiment removes its toxic when it ends, and can be stopped with one command (`cargo run --example chaos -- stop`), which removes every toxic.
5. **Everything is written up**, in `chaos/FINDINGS.md`: what was broken, what was expected, what happened in SLO terms, and what will change.

## Step 2: Toxiproxy
<!-- bite: d63de0bf-4967-48a1-b089-6565781e8813 -->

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

(Pin a version tag in real use.) Then the load environment's API settings point at the proxies instead of the real services: `DATABASE_URL=postgres://...@localhost:25432/mamaput`, `CACHE_REDIS_URL=redis://localhost:26379`, `PAYSTACK_BASE_URL=http://localhost:24010`. Nothing else changes; the API doesn't know.

## Seeing where Toxiproxy sits
<!-- bite: 3571ad1a-80b6-405f-8fbf-ebfbedc29f61 -->

Between the API and each of its dependencies, controlled from the side.

![Toxiproxy sits between the API and what it depends on: the API reaches Postgres at localhost:25432, the cache Redis at localhost:26379 and the fake Paystack at localhost:24010; the chaos example adds a toxic, latency, timeout or cut, through Toxiproxy's own API on 8474, while k6 sends the lunch rush at the gateway](../../../images/ax-toxiproxy.svg)

## Step 3: the experiment runner
<!-- bite: 2248ca14-daef-49db-8b34-908ab791cc02 -->

Toxiproxy has an HTTP API on port 8474. `examples/chaos.rs` wraps the three calls we need with reqwest — the same client the API uses for Paystack, here with no timeout of its own to speak of, because the experiment must not die when the thing it broke does:

```rust
const TOXI: &str = "http://localhost:8474";

async fn add_toxic(client: &reqwest::Client, proxy: &str, name: &str, kind: &str, attributes: serde_json::Value) -> Result<(), Box<dyn Error>> {
    let res = client.post(format!("{TOXI}/proxies/{proxy}/toxics"))
        .json(&json!({ "name": name, "type": kind, "stream": "downstream", "toxicity": 1, "attributes": attributes }))
        .send().await?;
    if !res.status().is_success() { return Err(format!("toxiproxy: {}", res.status()).into()); }
    Ok(())
}

async fn remove_toxic(client: &reqwest::Client, proxy: &str, name: &str) -> Result<(), Box<dyn Error>> {
    client.delete(format!("{TOXI}/proxies/{proxy}/toxics/{name}")).send().await?;
    Ok(())
}

async fn set_enabled(client: &reqwest::Client, proxy: &str, enabled: bool) -> Result<(), Box<dyn Error>> {
    client.post(format!("{TOXI}/proxies/{proxy}")).json(&json!({ "enabled": enabled })).send().await?;
    Ok(())
}
```

And one runner runs an experiment the same way every time, while the lunch rush runs at a steady 40 visits a second (`constant-arrival-rate`):

```rust
async fn experiment(
    name: &str, hypothesis: &str,
    inject: impl Future<Output = Result<(), Box<dyn Error>>>,
    undo: impl Future<Output = Result<(), Box<dyn Error>>>,
) {
    println!("{name}\nhypothesis: {hypothesis}");
    let before = slis("5m").await;                     // steady state, read from Prometheus's HTTP API
    let outcome = async {
        inject.await?;
        // 10 minutes broken — or until Ctrl+C, which still runs the undo below.
        tokio::select! {
            _ = tokio::time::sleep(Duration::from_secs(600)) => {}
            _ = tokio::signal::ctrl_c() => println!("stopped early; removing the toxic"),
        }
        println!("during {}", slis("10m").await);
        Ok::<(), Box<dyn Error>>(())
    }.await;
    undo.await.expect("undo removes the toxic");       // always, even on Ctrl+C or an error
    if let Err(e) = outcome { eprintln!("{name} failed: {e}"); }
    tokio::time::sleep(Duration::from_secs(300)).await;
    println!("before {before} after {}", slis("5m").await);
}
```

`slis()` asks Prometheus (`GET /api/v1/query`) for part 1's recording rules: the error ratio and burn rate of each SLI over the window. So every experiment is reported in the same words as an incident: **how much budget would this have cost?**

## Step 4: experiment 1, Paystack hangs
<!-- bite: d72e2f06-ae5c-488b-9e5c-a33d35e0de3a -->

**Hypothesis**: "With Paystack answering after 5 seconds, checkout answers quickly, because [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-1|Payments and Webhooks 1]]' client has a timeout. Orders themselves are unaffected."

```rust
inject: add_toxic(client, "paystack", "slow", "latency", json!({ "latency": 5000 })),
undo:   remove_toxic(client, "paystack", "slow"),
```

**What happens**: every checkout takes over 5 seconds, and none of them fail. The Paystack client waits up to **8 seconds** (the timeout `main` builds it with), and Paystack answers in 5. So every checkout is "bad" for the order SLI (over 800 ms), and since one in two order-SLI requests is a checkout, about half the SLI is bad: a burn rate around 0.5 ÷ 0.005 = 100. The fast-burn alert fires in minutes. The deadline was there, and it was too generous to defend anything.

**The finding**: slow is worse than down ([[backend/frameworks/axum/07-more-than-one-service/074-calling-services-safely-1|Calling Other Services Safely 1]]' own lesson). Paystack normally answers in well under a second; an 8-second allowance spends the customer's patience long before it spends ours.

**The fix**: the Paystack client's timeout becomes **2 seconds** where `main` builds it — per call, because one shared client carries one timeout, and every Paystack call we make (initialize, verify, refund) is expected to answer inside 2 seconds or not at all. Run it again: the first checkouts wait 2 seconds and answer a fast `502`; the SLI is still burning (a customer who can't pay can't order), but the answer is honest, no task is held for 5 seconds, and most of the spike's traffic is spent on things that can succeed. Note what this stack does **not** have: no circuit breaker sits on the Paystack client (the breaker from Calling Other Services Safely 2 protects notifications' calls to the API, a different direction). A breaker there is a reasonable next step; this experiment's fix is the deadline, because that is what turned slowness into failures at all.

## Step 5: experiment 2, a slow database
<!-- bite: aa4cb57f-f9c0-44b8-b58e-d5974ebf5ef5 -->

**Hypothesis**: "With 200 ms added to every Postgres round trip, orders slow down but stay within 800 ms at lunch."

```rust
inject: add_toxic(client, "postgres", "slow", "latency", json!({ "latency": 200 })),
```

**What happens**: the lunch rush falls over. Not slowly: the order latency climbs and keeps climbing for the whole ten minutes. The arithmetic shows why:

![Each order makes 5 trips to Postgres while holding one of 10 pool connections; with 10 ms a trip the pool can do 200 orders a second; with 100 ms added, 18.2; with 200 ms added, 9.52, below the lunch rush's 10, so orders queue without limit](../../../images/ax-chaos-pool.svg)

Placing an order makes 5 round trips while holding a pool connection (`BEGIN`, the guarded stock update, the order insert, the outbox row in the same transaction, `COMMIT`) — the count is the same shape as Express's, because the statements, not the framework, are what hold the connection. At 10 ms each, a connection is held 50 ms, so 10 connections do 200 orders a second: plenty. At 210 ms each, it's held 1.05 seconds, and 10 connections do 9.52 a second. The lunch rush sends 10. That's Load Testing 2's cliff, reached from the other side: the capacity fell below the load. And sqlx's pool, as `main` builds it, waits for a connection without a limit of its own that a request would feel — so the queue grows until clients give up.

At +100 ms the pool still keeps up (18.2 a second), so the hypothesis was right about small slowdowns and wrong about big ones. A database 200 ms away isn't fanciful: it's what you get if the database is in Europe and the API in Lagos.

**The fixes**:

1. **A wait limit on the pool, mapped to an honest answer.** sqlx's pool takes an `acquire_timeout`: set it to 2 seconds where `main` builds the pool, and where the store begins a transaction, map `sqlx::Error::PoolTimedOut` to the `Busy` outcome [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]] already has — the customer gets `409 busy-try-again` in about 2 seconds instead of waiting for ever. (Load Testing 2's shedding, for the pool.)
2. **Fewer round trips stay a ticket, not this lesson's fix.** Axum's guarded stock update is already one statement, as Express's CTE made it; the remaining trips are the insert and the outbox row, which must stay in the transaction. Count them, and spend effort where the arithmetic points.
3. A ticket alert on the pool sitting at zero idle while requests wait (`pg_pool_idle` from Load Testing 1, at 0 for 5 minutes): the cause behind this kind of burn.

## Step 6: experiment 3, the cache, two ways
<!-- bite: c4e32a08-1f59-4a8d-81c1-1900653099ec -->

**Hypothesis**: "With the cache Redis gone, the menu is served from Postgres ([[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching 1]]' fallback), and stays under 300 ms."

There are two very different ways for Redis to be "gone", and this experiment runs both:

```rust
// 3a: refused. Connections are rejected at once, like a crashed server.
inject: set_enabled(client, "cache-redis", false),

// 3b: hanging. Connections stay open but no data comes back, like a network fault.
inject: add_toxic(client, "cache-redis", "hang", "timeout", json!({ "timeout": 0 })),
```

**What happens**:

1. **Refused**: exactly as hoped. The redis client fails at once, `get_or_load` falls through to Postgres, and the menu answers in about 20 ms. The SLI doesn't move.
2. **Hanging**: every menu request waits for the cache read to time out before falling through — the redis client's own timeouts are what bound it, and they make the menu's p95 jump from about 5 ms to a few hundred. Still under 300 in this run, so the SLI survives, but only just: any other slowness on top of it and the menu misses its target. And every one of those waits is a request held in memory.

**The finding**: a fallback that runs **after** a timeout makes every request pay the timeout. **The fix**: bound the cache read in our own code — wrap the Redis store's get in `tokio::time::timeout(Duration::from_millis(200), …)` and treat a timeout exactly like a miss, so the fallback to Postgres starts at 200 ms by our decision, not whenever the client library gives up. (A breaker around the cache, as Express added, is the stronger version; the timeout is the one-line fix this stack needed first, because its redis client already returns errors rather than queueing offline.)

## Step 7: experiment 4, notifications stops
<!-- bite: 52fba0e2-3838-448e-bf78-92febe625a05 -->

**Hypothesis**: "With notifications stopped for 5 minutes, no SLI moves; receipts arrive late, not never."

This one needs no proxy: stop the notifications process to inject, and start it again to undo. The script version sends it `SIGTERM` by its process id.

**What happens**: just that, which is the good news. The API keeps writing events to the outbox, the relay keeps putting them on the stream, and they wait there for notifications' durable consumer:

![Notifications stopped for 5 minutes at 2 order events a second: 600 events wait in the ORDERS stream, nothing is lost, and when it comes back it handles 50 a second while 2 more arrive, so it catches up in 12.5 s; receipts arrive late, not never](../../../images/ax-chaos-backlog.svg)

That's [[backend/frameworks/axum/07-more-than-one-service/069-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]' whole reason for events and the outbox, seen working: one service down, the others don't notice.

**The finding** is about watching, not about the code: **no alert fired**. `mamaput_outbox_oldest_unpublished_seconds` stays at zero (the relay was fine; it's the consumer that stopped), and nothing measured how far behind the `notifications` durable consumer is. If notifications had stayed down all afternoon, the first sign would have been customers asking where their receipts were.

**The fix**: a gauge `mamaput_consumer_pending{reader}` in notifications, set every 15 seconds from JetStream's `ConsumerInfo.num_pending` for the `notifications` consumer (a small spawned task beside the reader, using the same `get_stream(..).consumer_info(..)` call the reader test uses), and a ticket alert when any reader is more than 500 events behind for 10 minutes.

## Step 8: making it a habit
<!-- bite: dbae7299-b535-45d3-b2ba-e7fd12dba488 -->

Four experiments found three real problems that every review had missed. That's typical, and it's why experiments aren't a one-off:

1. **Keep them as commands**: `cargo run --example chaos -- paystack-slow`, `db-slow`, `cache-refused`, `cache-hang`, `notifications-down`. Each is a match arm in `chaos.rs`.
2. **Run one before every big release**, and all of them after any change to a defence (a timeout, a breaker setting, a pool size).
3. **A game day each quarter**: the team runs them together in staging, and whoever is on call practises the runbook for each alert that fires. Time how long it took to notice and to explain.
4. **Add experiments when incidents teach you something.** Every real outage is a hypothesis you didn't think to test.

## The Rust in this lesson
<!-- bite: a7f0ac95-01dc-475d-b47c-a3aa4acd4d08 -->

1. **`impl Future` arguments**, `inject: impl Future<Output = …>`: any async block fits, so each experiment passes its toxic inline without a trait or a boxed future.
2. **An async block raced with `tokio::select!`**: the 10-minute sleep and Ctrl+C race; whichever finishes first, the code after the `select!` — the undo — still runs. That is the `finally` of other languages, spelled the Rust way.
3. **`.timeout()` on a reqwest client builder** changes one shared client's every call; a per-request `.timeout(..)` on the `RequestBuilder` changes one call. The Paystack fix uses the builder in `main` because the 2-second promise should apply to initialize, verify and refund alike.
4. **`sqlx::Error::PoolTimedOut` matched in the store**: the pool's acquire timeout surfaces as that one variant, so mapping it to the existing `Busy` outcome is a `match` arm, not a new error type.
5. **`tokio::time::timeout` around a cache get**: the timeout future drops the inner future on expiry, which for a redis get is safe to abandon — the command is idempotent and unanswered, and the fallback reads Postgres instead.

## Your project so far
<!-- bite: dc58ab8a-281c-437e-b275-cd53f659514a -->

```text
mama-put/
├── chaos/                               ← NEW
│   ├── README.md                        ← the rules: staging, one thing at a time, hypothesis first
│   ├── FINDINGS.md                      ← the four experiments and their findings
│   └── toxiproxy.json                   ← postgres, cache-redis and paystack proxies
├── examples/chaos.rs                    ← NEW: Toxiproxy wrappers, the runner, five experiments, `stop`
├── deploy/alerts.yml                    ← consumer-pending and pool-idle tickets
└── src/
    ├── main.rs                          ← Paystack client timeout 2 s; pool acquire_timeout 2 s
    ├── payments/                        ← (the 2 s lives where the client is built)
    ├── orders/store.rs                  ← PoolTimedOut mapped to Busy
    ├── cache/ (redis store)             ← get wrapped in a 200 ms timeout, treated as a miss
    └── notifications/main.rs            ← mamaput_consumer_pending{reader} gauge task
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 8685502b-28cf-4554-905b-266b0f3f0bf5 -->

1. **Breaking things without a hypothesis.** Then nothing can surprise you, and nothing is learned.
2. **Testing only "down".** Refused connections are the easy case. Hangs and slowness are where defences fail.
3. **A breaker that only counts errors.** If a slow call succeeds, the breaker never opens. Deadlines turn slowness into failures it can count.
4. **Only watching what the experiment broke.** Check that the right alert fired. An outage nobody is told about is a finding.
5. **A toxic left behind.** Remove it when the experiment ends, and have one command that removes them all.

## Check your understanding
<!-- bite: a2d11ea5-280a-4d92-80eb-74c601675c9d -->

Try each one before you open the answer.

1. <!-- q: mcq id="f08b50ac" -->
   A client calls a partner with an 8-second timeout and a breaker that opens after 5 failures. The partner starts answering every call successfully, after 6 seconds. What does the breaker do?

   - [x] Nothing: no call fails, so it stays closed while every call takes 6 s
   - [ ] It opens after 5 calls
   - [ ] It goes half-open
   - [ ] It opens after 10 seconds

   <details><summary>Answer</summary>

   It stays closed. A breaker counts failures, and a 6-second success inside an 8-second timeout isn't one. A deadline close to the partner's normal speed turns the slowness into timeouts the breaker can count — which is why the fix here was the deadline itself.

   </details>

2. <!-- q: mcq id="f76ad5cb" -->
   Each order holds a pool connection for 4 database round trips. The pool has 20 connections. With 50 ms added to every round trip (from 5 ms to 55 ms), how many orders a second can the pool do?

   - [x] About 91
   - [ ] About 364
   - [ ] About 1,000
   - [ ] About 20

   <details><summary>Answer</summary>

   Each order holds a connection for 4 × 55 ms = 220 ms. 20 connections ÷ 0.22 s ≈ 91 orders a second. (Before the slowdown: 4 × 5 = 20 ms each, so 1,000 a second.)

   </details>

3. <!-- q: open id="801f6e8c" -->
   The cache Redis is "down" in two experiments: once with connections refused, once with connections that stay open but never answer. Why does the second one slow the menu and the first doesn't?

   <details><summary>Answer</summary>

   A refused connection fails at once, so the cache falls through to Postgres immediately. A hanging connection fails only when the read times out, so every menu request waits for that timeout before falling through. Bounding the cache read with our own 200 ms timeout makes the wait ours to choose.

   </details>

4. <!-- q: mcq id="60d95f76" -->
   A consumer is stopped for 8 minutes while 3 events a second arrive. When it restarts it handles 40 a second. How long until it has caught up?

   - [x] About 39 s
   - [ ] 36 s
   - [ ] 12 s
   - [ ] 8 minutes

   <details><summary>Answer</summary>

   3 × 480 s = 1,440 events wait. It clears 40 − 3 = 37 a second of backlog, so 1,440 ÷ 37 ≈ 39 s.

   </details>

5. <!-- q: open id="c82b5cb7" -->
   Experiment 4 stopped notifications for 5 minutes, no SLI moved, and receipts all arrived. Why is it still written up as a finding?

   <details><summary>Answer</summary>

   Because no alert fired. The outbox gauge watches the relay, not the consumer, and nothing measured how far behind notifications' durable consumer was. Had it stayed down all afternoon, customers would have noticed before the team. The fix is a consumer-pending gauge and a ticket alert.

   </details>

6. <!-- q: exact id="6f7fa690" answer="200" -->
   Each order holds one of 10 pool connections for 5 round trips of 10 ms (50 ms in all) at normal speed. How many orders a second can the pool do before any slowdown?

   <details><summary>Answer</summary>

   200 a second: 10 connections ÷ 0.05 s each. That is the headroom the +200 ms toxic eats: at 210 ms a trip the hold is 1.05 s and the same pool does 9.52 a second — below the lunch rush's 10.

   </details>

## Practice
<!-- bite: e19d23c3-dc77-4313-a041-86fce350bc1a -->

1. Start Toxiproxy with the three proxies, point the load environment's API at them, and check the lunch rush still passes with no toxics.
2. Write `examples/chaos.rs` with the wrappers, the runner and the five experiments.
3. Run each experiment, write the hypothesis and the result in `chaos/FINDINGS.md` in SLO terms, then make the fixes and run each one again.

**Done when** each experiment has a before-and-after entry in `FINDINGS.md`; after the fixes, Paystack at 5 s gives fast `502`s within 2 seconds, the hanging cache costs a bounded 200 ms fallback rather than the whole experiment, the +200 ms database answers `409 busy-try-again` fast instead of queueing, and stopping notifications fires the consumer-pending ticket within 10 minutes; and `cargo run --example chaos -- stop` leaves no toxics behind.

## Before moving on
<!-- bite: b16cdc33-e924-4a98-8366-95b24fc44232 -->

The defences have now been seen working, and three that didn't quite work have been fixed: a deadline too generous to defend, a pool with no wait limit, and a fallback that paid a timeout on every request. Each fix came from a written guess that turned out wrong.

These were failures of the machinery. But your list from the start of this subject had other failures in it, the ones **customers** cause: signing up twice with the same email, five wrong passwords in a row, asking for three reset links and clicking the oldest, logging out and pressing back. Mama Put doesn't even have password reset yet. Which of those does it survive?

**Next:** [[backend/frameworks/axum/08-production/090-breaking-it-on-purpose-1|Breaking It on Purpose 1: Accounts and Sessions]]. Your scenarios as tests, starting with accounts, and the password reset and session ending they need.

## Related
<!-- bite: 62258c8f-1cf9-426f-9a8e-5c1d8dabd180 -->

- [[backend/14-production-engineering/05-chaos-testing/index|Chaos Testing]] in the core: a chaos proxy, timeouts, retries and a breaker, measured
- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience Patterns]]: timeouts, retries, breakers and bulkheads as patterns
- [[backend/frameworks/axum/08-production/088-slos-and-chaos-1|Previous: SLOs and Chaos 1]]

## About this lesson
<!-- bite: a261e6a7-f4a7-4249-a88b-d183535d41d3 -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/082-slos-and-chaos-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/088-slos-and-chaos-1|SLOs and Chaos 1]] (the runner is a Rust example, `examples/chaos.rs`, with the undo raced against Ctrl+C in a `tokio::select!`; there is no breaker on the Paystack client in this stack — Calling Other Services Safely 2's breaker protects notifications' calls — so experiment 1's fix is the 2-second client deadline alone; experiment 2's fix is sqlx's `acquire_timeout` mapped to the existing `Busy` outcome, the guarded stock update already being one trip; experiment 3's fix is a 200 ms `tokio::time::timeout` around the cache read; experiment 4's gauge reads JetStream `ConsumerInfo.num_pending`), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 89, part 2 of 2 on SLOs and chaos, in [[backend/frameworks/axum/index|Axum]]. Covers rules for experiments (staging, one change, hypothesis, a way to stop, write-ups), Toxiproxy proxies and its HTTP API, an experiment runner that reports in SLO terms, four experiments (Paystack slow, Postgres +200 ms, cache Redis refused and hanging, notifications stopped) with their findings and fixes (a 2 s Paystack deadline, pool acquire timeout mapped to busy, a bounded cache read, a consumer-pending gauge), and making experiments a habit with game days. Written against Toxiproxy 2; not run yet, so each "what happens" is the predicted result, to be checked against the real run.
