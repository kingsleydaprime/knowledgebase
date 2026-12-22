---
id: 1aeb0749-7907-4d80-bd5d-0fb1d04c33b7
---

# Load Testing 2: Stress, Spikes, Soaks and WebSockets

**A stress test raises the load past normal, step by step, to see what gives first and how.**

## Before you start
<!-- bite: 9fe6a9c7-b04c-46de-8fe0-e42082154728 -->

You should have the k6 set-up, the visit script and the lunch rush from [[backend/frameworks/axum/08-production/086-load-testing-1|Load Testing 1]], [[backend/frameworks/axum/08-production/085-async-pitfalls-in-production|Async Pitfalls in Production]] (what hashing costs, and where it runs), and the rider chat from [[backend/frameworks/axum/05-what-real-products-need/056-websockets-2|WebSockets 2]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] and [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run stress and breakpoint tests, and explain why latency climbs without limit past capacity.
2. Work out a capacity from how many cores there are and how long each job holds one.
3. Shed load on purpose so a spike recovers in seconds instead of minutes.
4. Run a soak test and know what to watch, and load-test the rider chat's WebSockets.

## What stress, spike and soak tests are
<!-- bite: b6455f04-9686-4b92-9fbf-056fd08b3165 -->

The lunch rush passed at 40 visits a second. But the radio mention will bring hundreds of new customers in one minute, all signing up at once, and the rider chat has never had more than a dozen conversations open. Where is Mama Put's limit, what happens past it, and what breaks only after hours? **A spike test jumps to a very high load all at once, to see whether the system survives and how quickly it recovers. A soak test runs an ordinary load for hours, to catch the problems that grow slowly.** Together they answer three questions the lunch rush can't: where is the edge, what happens at the edge, and what happens over time.

This is part 2 of 2 on load testing. It uses the same environment, fakes and visit script as part 1.

## Where we stopped
<!-- bite: 7097a390-86c2-4791-88e2-05c297b8ff71 -->

Load Testing 1 gave Mama Put a smoke test and a lunch rush that pass at 40 visits a second, with the results written down. Its visits used 50 customers who logged in once, in `setup()`. The radio mention won't look like that: most of those listeners have never used Mama Put. They'll **sign up and log in**, and [[backend/frameworks/axum/04-who-can-do-what/030-authentication-1|Authentication 1]]' argon2 makes each of those deliberately expensive.

## Think of it like this
<!-- bite: dd4bcf5b-3105-43fd-81a6-81b651119296 -->

A danfo bus holds 18 people. At 17 passengers everyone sits, and the bus moves at its normal speed. At 25, it doesn't get a little slower: 7 people stand at the bus stop, and the next bus is 10 minutes away. At 40, the bus stop has a crowd that grows every minute, and someone arriving now will wait an hour.

Past capacity, a queue doesn't grow a little. It grows **every second**, by however many more arrive than leave. That's why systems seem fine right up to a point, and then fall off a cliff.

**Where the picture stops working.** People at a bus stop give up and walk. Requests in a queue wait until they time out, still taking memory, and the client often retries, adding one more to the crowd. Step 4's shedding is the conductor telling people at once that this bus is full.

## Terms used in this lesson
<!-- bite: c41560ac-4cc1-43ed-91a2-15e03fc0b499 -->

1. **Capacity**: This is the most work per second the system can finish. Past it, work arrives faster than it leaves.
2. **Bottleneck**: This is the one part that reaches its capacity first and so sets the capacity of the whole.
3. **Blocking pool**: This is Tokio's set of background threads for work that must not pause half-way — argon2 hashing among it (Async Pitfalls). It has far more threads than cores; cores are what CPU work runs out of.
4. **Load shedding**: This means refusing work quickly (`503` with `Retry-After`) when it couldn't be finished in time anyway, so the rest can be served fast.
5. **Breakpoint**: This is the load at which the system stops meeting its thresholds.
6. **Soak**: This is a long test at ordinary load, to find slow growth: leaks, lost connections, full disks.

## Step 1: what logins cost
<!-- bite: 77990412-e1cc-4edc-9329-0d9dc97b97bd -->

Start with arithmetic, before any test. Authentication 1's argon2id takes about **50 ms** of CPU per hash. It doesn't run on the worker threads: [[backend/frameworks/axum/08-production/085-async-pitfalls-in-production|Async Pitfalls]] sent it to Tokio's **blocking pool**, and that pool has hundreds of threads — but threads are not the limit for CPU work. **Cores** are: two hashes cannot use the same core at the same instant, however many threads ask. On a 4-core machine:

```text
capacity = cores ÷ CPU time per job = 4 ÷ 0.05 s = 80 hashes a second, per API process
```

Every signup and every login is one hash. So one API process can sign up and log in at most about 80 people a second, however fast the rest of the code is. That number is a guess until it's measured. The stress test measures it.

The same rule works for anything with a fixed number of workers: **capacity = workers ÷ time each job holds one**. The Postgres pool (10 connections), the worker's job concurrency, the notification sender's deliveries: each has a capacity you can work out on paper first.

## Step 2: a stress test, in steps
<!-- bite: e0c74d51-5a00-40b9-a943-9e04b7f65abf -->

`load/stress-logins.js` sends signups and logins at a rising rate, two minutes per step:

```js
export const options = {
  scenarios: {
    newcomers: {
      executor: "ramping-arrival-rate",
      startRate: 20, timeUnit: "1s", preAllocatedVUs: 300, maxVUs: 2000,
      stages: [
        { duration: "10s", target: 20 }, { duration: "2m", target: 20 },
        { duration: "10s", target: 40 }, { duration: "2m", target: 40 },
        { duration: "10s", target: 60 }, { duration: "2m", target: 60 },
        { duration: "10s", target: 80 }, { duration: "2m", target: 80 },
        { duration: "10s", target: 100 }, { duration: "2m", target: 100 },
        { duration: "10s", target: 120 }, { duration: "2m", target: 120 },
      ],
    },
  },
  thresholds: { "http_req_duration{name:login}": ["p(95)<1000"] },
};

export default function () {
  const email = `stress-${__VU}-${__ITER}-${Date.now()}@mamaput.test`;
  const body = JSON.stringify({ email, password: "a-long-test-password", name: "Stress" });
  const params = { headers: { "Content-Type": "application/json" } };
  http.post(`${__ENV.BASE_URL}/v2/auth/signup`, body, { ...params, tags: { name: "signup" } });
  http.post(`${__ENV.BASE_URL}/v2/auth/login`, body, { ...params, tags: { name: "login" } });
}
```

Each visit makes **two** hashes (signup, then login), so the hash rate is twice the arrival rate. Read the results as hashes per second. (The login limit from [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]] is per address, and every request here comes from one address: this test runs with it raised in the load environment, and says so in `load/README.md`.)

## Seeing the cliff
<!-- bite: a622f8ef-d9a1-43d7-97f7-3a45a2a6e5b9 -->

Hashes per second against the queue, one step at a time, if 4 cores really do 80 a second.

![Stress test on logins, 2 minutes per step: with 4 cores and 50 ms of CPU a hash the server does 80 a second; up to 80 nothing queues; at 100 a second 2,400 are waiting after the step; at 120 the queue carries on growing to 7,200, and the newest login waits 90 s](../../../images/ax-stress-steps.svg)

Up to 80 a second: nothing waits, logins take their 50 ms. At 100: 20 more arrive than leave **every second**, so after two minutes 2,400 are waiting. At 120 the queue carries on from there, and grows by 40 a second, to 7,200. The newest login waits 7,200 ÷ 80 = 90 seconds. Long before that, the phone app has given up, and the customer has tapped "Log in" again.

There's no "a bit slow" in between. Under capacity, fine; over it, the wait grows for as long as the overload lasts. Your measured cliff will be where your hashes really are, which is the point of running it.

What to do about it:

1. **Give the machine cores**: hashing is CPU work, so capacity is cores ÷ 50 ms. (Tokio's blocking pool already has more threads than cores; adding threads beyond cores changes nothing for argon2 — Async Pitfalls' rule.)
2. **Run more copies of the API** behind the gateway. Each has its own cores' worth.
3. **Never weaken the hash to go faster.** The cost is what protects passwords (Authentication 1).
4. **Refuse quickly when full**, so the queue can't grow without limit. That's step 4.

## Step 3: the breakpoint
<!-- bite: 0d7e887b-74bc-4ff0-aabf-6746af5ee946 -->

The stress test shows the cliff for logins. The **breakpoint test** finds the whole system's limit for the ordinary visit mix: raise the arrival rate slowly until a threshold breaks, and stop there.

```js
export const options = {
  scenarios: {
    climb: {
      executor: "ramping-arrival-rate", startRate: 10, timeUnit: "1s",
      preAllocatedVUs: 1000, maxVUs: 5000,
      stages: [{ duration: "30m", target: 400 }],             // slowly, so you can see where
    },
  },
  thresholds: {
    "http_req_duration{name:menu}": [{ threshold: "p(95)<300", abortOnFail: true, delayAbortEval: "1m" }],
    http_req_failed: [{ threshold: "rate<0.01", abortOnFail: true }],
  },
};
```

`abortOnFail` stops the test the moment a threshold breaks; the time it stopped tells you the rate. Write it in `RESULTS.md` along with **what broke first**: was it CPU pegged at 100% (hashing, most likely), the pool's idle count pinned at 0, Postgres, or Redis? That's your bottleneck, and the next thing to fix or scale. For the rest of this lesson, say Mama Put's breakpoint is **200 requests a second** per API copy.

## Step 4: surviving a spike
<!-- bite: 95943a79-b7ef-42ba-8c5f-d5870cf9f1ec -->

The radio mention: for 30 seconds, 400 requests a second, against a capacity of 200. What happens next depends on one decision: **queue everything**, or **refuse what can't be done in time**.

![A promotion brings 400 requests a second for 30 s to a server that does 200: queued, 6,000 are waiting at the end, the last waited 30 s, and it takes 37.5 s more to recover at 40 a second; shedding at 1 s of queue keeps 200 waiting, refuses 5,800 at once with 503 and Retry-After, and recovers in 1.25 s](../../../images/ax-spike.svg)

Queuing everything feels kinder, and it's worse. Every request in that queue waits up to 30 seconds, most of the customers have given up by then (and their phones retried, adding to the queue), and even after the spike ends, normal customers wait over half a minute more while the backlog drains.

Shedding keeps the queue short: whatever can be served within about a second is served fast; the rest get an immediate `503 Service Unavailable` with `Retry-After: 2`, which the phone app shows as "Busy, trying again…" and retries with jitter. The system is back to normal 1.25 seconds after the spike.

Mama Put sheds at the **gateway** — the door every request already passes through, so one counter protects the whole system behind it (and, with several API copies, it is shared, where per-copy counters in Express's API were not). `gateway/src/shed.rs`:

```rust
/// How many requests are in progress, in each lane. Shared by every task in this process.
#[derive(Clone, Default)]
pub struct Shedder {
    login: Arc<AtomicUsize>,   // signup + login: about one second of hashing
    general: Arc<AtomicUsize>, // everything else
}

/// Gives the slot back when dropped — however the request ended, including a client
/// hanging up half-way (Async Pitfalls' cancellation rule, in the shape that matters here).
struct SlotGuard(Arc<AtomicUsize>);

impl Drop for SlotGuard {
    fn drop(&mut self) {
        self.0.fetch_sub(1, Ordering::SeqCst);
    }
}

pub async fn shed(State(shedder): State<Shedder>, req: Request, next: Next) -> Response {
    let path = req.uri().path();
    // Streams and sockets stay open for minutes by design; shedding them breaks the kitchen.
    if path == "/v2/kitchen/stream" || path == "/v2/chat" {
        return next.run(req).await;
    }
    let (counter, max) = if path == "/v2/auth/login" || path == "/v2/auth/signup" {
        (&shedder.login, 80)
    } else {
        (&shedder.general, 200)
    };
    if counter.load(Ordering::SeqCst) >= max {
        metrics::counter!("mamaput_shed_total", "lane" => lane_name(max)).increment(1);
        return shed_problem(); // 503 problem details, Retry-After: 2 — step 4's contract with the phone app
    }
    counter.fetch_add(1, Ordering::SeqCst);
    let _guard = SlotGuard(counter.clone());
    next.run(req).await
}
```

1. **Logins and signups**: at most 80 in progress, about a second's worth for 4 cores. The 81st gets a 503 at once instead of a 90-second wait.
2. **Everything else**: at most 200 in progress — one second of queue at the breakpoint capacity — except the kitchen stream and the rider chat, which must keep working.
3. **The guard is a `Drop` type**: the slot comes back when the future is dropped half-way (a client hang-up, a timeout), not only when the response finishes. Decrementing "after the await" would leak a slot per hang-up, and the shedder would slowly strangle a healthy system — the soak in step 5 is how you'd catch exactly that.

Then run the spike, `load/spike.js`: 40 visits a second for 2 minutes, 400 for 30 seconds, back to 40 for 3 minutes. Pass means: the p95 for the visits that weren't shed is under its threshold during the spike, every refused request was a fast `503` (not a timeout), and the p95 is back to normal within 10 seconds of the spike ending.

## Step 5: a soak
<!-- bite: 86cab817-5729-4a37-933d-1b224c81c74c -->

Some bugs need hours. Here's one shaped by this stack: a new reporting route wants a "warm" connection per dish, and caches them in `AppState`:

```rust
// NEVER write this: a connection held in a map is a connection the pool will never see again.
state.warm_conns.lock().unwrap()
    .entry(dish_id).or_insert_with(|| pool.acquire().await.unwrap());
```

sqlx returns a connection to the pool when it is **dropped** — which is why holding it is the leak: the map keeps the `PgConnection` (and its pool slot) alive for ever, one per dish ever reported on. If it happens once in 50,000 requests, a 10-minute test never sees it:

![One pool connection held forever in every 50,000 requests, at 20 requests a second: a 10-minute test loses 0.24 of a connection and passes; an 8-hour soak empties the pool of 10 after about 6.9 hours](../../../images/ax-soak-pool.svg)

20 requests a second is 72,000 an hour, so 1.44 connections lost an hour. The pool of 10 is empty after about 6.9 hours, and from then on **every** request waits for a connection that never comes. In production that's Tuesday afternoon, after Monday morning's deploy.

The soak test is the lunch-rush visit at `constant-arrival-rate`, 20 a second, for **8 hours**, overnight. Watch the things that grow:

1. **The pool**: `pool.size()` and `pool.num_idle()` (our `pg_pool_idle` gauge from Load Testing 1). Idle should stay above zero and size at 10; waiting grows when held connections eat the pool.
2. **Redis memory** (`used_memory` from `redis-cli info memory`), for keys written without an expiry.
3. **Table sizes**: `idempotency_keys`, `outbox`, `deliveries`. Anything without a cleanup job grows forever.
4. **Disk**: logs and Docker's own files.
5. **Open connections**: `pg_stat_activity` count, open sockets.
6. **The shedder's counters**: in-flight should return to the same resting value after every burst. A resting value that only ever climbs is the Drop-guard bug above, caught early.

A soak **passes** when the graph of each of those is flat at the end. The fix for this one is the rule from [[backend/frameworks/axum/08-production/085-async-pitfalls-in-production|Async Pitfalls]]: never store a connection; borrow one from the pool for one query (`pool.execute(…)`), and let `Drop` give it back.

## Step 6: WebSockets under load
<!-- bite: 3fb84720-cf19-4523-bdd7-475f38b7fb2a -->

The rider chat ([[backend/frameworks/axum/05-what-real-products-need/056-websockets-2|WebSockets 2]]) is a different kind of load: few requests, many **open connections**, and messages that must arrive quickly. The test, `load/chat.js`, uses k6's WebSockets module. Every pair of virtual users shares one chat: even numbers play the customer, odd ones the rider. Each pair needs a seeded order with that rider assigned (the load seed creates them), a ticket from `POST /v2/chat-tickets` (the join rule is checked at issue time, as in WebSockets 1), then the socket:

```js
import { WebSocket } from "k6/websockets";
import { Trend } from "k6/metrics";

const delivery = new Trend("chat_delivery_ms", true);

export const options = {
  scenarios: { chats: { executor: "constant-vus", vus: 1000, duration: "10m" } },   // 500 chats
  thresholds: { chat_delivery_ms: ["p(95)<500"], ws_connecting: ["p(95)<1000"] },
};

export default function () {
  const chatId = Math.floor((__VU - 1) / 2) + 1;
  const ticket = getTicket(__VU, chatId);                    // POST /v2/chat-tickets with this VU's token
  const ws = new WebSocket(`${__ENV.WS_URL}/v2/chat?ticket=${ticket}`);

  ws.onopen = () => {
    ws.setInterval(() => ws.send(JSON.stringify({
      type: "send", clientId: `${__VU}-${Date.now()}`, body: `sent:${Date.now()}`,
    })), 10_000);
  };
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.type === "message" && m.senderId !== userIdOf(__VU)) {
      delivery.add(Date.now() - Number(m.body.split(":")[1]));   // the same machine's clock, so this is fair
    }
  };
  ws.setTimeout(() => ws.close(), 9 * 60 * 1000);
}
```

Run it against **two** API copies behind the gateway, so half the chats have the customer on one server and the rider on the other, and WebSockets 2's Redis channel has to carry them. Watch Redis's CPU and the counted-byte drops from WebSockets 2's backpressure, and run it once with a few VUs that never read (pause handling of messages), to see slow phones get dropped instead of slowing everyone.

## The Rust in this lesson
<!-- bite: f6a1d9b4-5652-469c-be4b-4df76ff1a091 -->

1. **`Arc<AtomicUsize>` counters in a `Clone` state struct**: every clone of the gateway's state shares the same two counters, the way [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Calling Other Services Safely 2]]' breakers are shared.
2. **A `Drop` guard holding an `Arc` clone**, `SlotGuard(counter.clone())`: the count goes down when the guard is dropped — response finished, future cancelled, handler panicked — because `Drop` runs in all three. This is Async Pitfalls' cancellation lesson doing load-shedding duty.
3. **`counter.load(Ordering::SeqCst) >= max` before `fetch_add`**: check-then-increment is two steps, so two requests can both pass the check at 79 and one extra slips through at 80. For a shedder that is fine (it is a soft limit, off by a hair under load); the guard's decrement is exact, which is what stops the slow leak.
4. **A `match` on the path inside middleware**: Axum routing already matched the route before `Router::layer` middleware runs, but the shedder only needs the path string — login, signup, stream, chat, everything else — so it reads `req.uri().path()` directly and stays a plain edge function.

## Your project so far
<!-- bite: 91cc8726-e24b-468b-b4f1-c977fa3b4ee3 -->

```text
mama-put/
├── load/
│   ├── stress-logins.js                 ← NEW: signups and logins, 20 → 120 a second in steps
│   ├── breakpoint.js                    ← NEW: climbs until a threshold aborts it
│   ├── spike.js                         ← NEW: 40 → 400 → 40 visits a second
│   ├── soak.js                          ← NEW: 20 a second for 8 hours
│   ├── chat.js                          ← NEW: 500 rider chats over WebSockets
│   └── RESULTS.md                       ← paper capacities next to measured ones; what broke first
└── gateway/src/
    ├── shed.rs                          ← NEW: Shedder (login 80, general 200), SlotGuard by Drop
    └── main.rs                          ← the shedder layer on the gateway router; exempt stream/chat inside it
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: fe187a5e-9a3c-4c74-bc5c-45af26331fe2 -->

1. **Expecting a gentle slowdown.** Past capacity, the queue grows every second. Find the cliff before your customers do.
2. **Queuing everything in a spike.** A long queue means everyone waits, then everyone retries. Refuse quickly what you can't serve in time.
3. **Weakening the password hash to pass a stress test.** Add cores, copies and shedding instead.
4. **Only short tests.** Leaks and lost connections need hours. Soak overnight before a big day.
5. **Testing WebSockets with HTTP tools.** Open connections and message delivery need their own test and their own metric.

## Check your understanding
<!-- bite: 9c130d60-eacb-40b1-9f1b-480ccc924ecc -->

Try each one before you open the answer.

1. <!-- q: mcq id="ecb56df8" -->
   The notification sender has 5 workers, and each message keeps one busy for 250 ms while it waits for the SMS provider. What is its capacity?

   - [x] 20 messages a second
   - [ ] 5 messages a second
   - [ ] 1.25 messages a second
   - [ ] 250 messages a second

   <details><summary>Answer</summary>

   Capacity = workers ÷ time each job holds one = 5 ÷ 0.25 s = 20 messages a second.

   </details>

2. <!-- q: mcq id="1ea0d5cd" -->
   A server can do 150 requests a second. For 40 seconds, 190 a second arrive, and nothing is refused. How many are waiting at the end, and how long does the newest wait?

   - [x] 1,600 waiting; the newest waits about 10.7 s
   - [ ] 40 waiting; the newest waits about 0.3 s
   - [ ] 7,600 waiting; the newest waits about 51 s
   - [ ] None: the server slows down instead

   <details><summary>Answer</summary>

   40 more arrive than leave every second (190 − 150), for 40 seconds: 1,600 waiting. At 150 a second, the newest waits 1,600 ÷ 150 ≈ 10.7 s.

   </details>

3. <!-- q: open id="6e50fbba" -->
   A spike brings 300 requests a second for 20 seconds to a server that does 200. Afterwards traffic is back to 50 a second. Without shedding, how long does recovery take after the spike ends? With shedding that keeps at most 200 waiting, how long?

   <details><summary>Answer</summary>

   Without shedding: (300 − 200) × 20 = 2,000 waiting; the server clears 200 − 50 = 150 a second of backlog, so 2,000 ÷ 150 ≈ 13.3 s. With shedding: at most 200 waiting, so 200 ÷ 150 ≈ 1.3 s, and the 1,800 others were told 503 straight away.

   </details>

4. <!-- q: mcq id="967d109a" -->
   A bug holds one pool connection for ever every 40,000 requests. The pool has 10 connections and the API gets 25 requests a second. About when does the pool run dry?

   - [x] After about 4.4 hours
   - [ ] After about 26 minutes
   - [ ] After about 44 hours
   - [ ] Never: the pool makes new connections

   <details><summary>Answer</summary>

   25 × 3,600 = 90,000 requests an hour, so 90,000 ÷ 40,000 = 2.25 connections lost an hour; 10 ÷ 2.25 ≈ 4.4 hours. A connection held in a map is never dropped, so the pool never gets it back or replaces it.

   </details>

5. <!-- q: open id="6e6c1322" -->
   In the shedder, the in-flight count is decremented by a guard's `Drop`, not by code after `next.run(req).await`. Why does that matter?

   <details><summary>Answer</summary>

   A client that hangs up half-way cancels the future, so code after the `.await` never runs — and the slot would never be given back. After enough hang-ups the shedder would refuse a healthy system. `Drop` runs however the future ends: finished, cancelled or panicked.

   </details>

6. <!-- q: exact id="4ac73f24" answer="80" -->
   Login hashing takes about 50 ms of CPU per hash. On a 4-core machine, how many hashes a second can one API process do (cores ÷ time per hash)?

   <details><summary>Answer</summary>

   80 a second: 4 ÷ 0.05 = 80. Tokio's blocking pool has far more threads than cores, but CPU work cannot use a core twice at once — cores, not threads, are the limit, which is why the stress test's cliff sits where the arithmetic says.

   </details>

## Practice
<!-- bite: c0c1dd02-bde7-4af3-84d1-08e9e83b77ff -->

1. Work out on paper the capacity of the login hashing (cores ÷ 50 ms), the Postgres pool (10 connections ÷ hold time) and the notification sender, and write the numbers in `RESULTS.md`.
2. Run `stress-logins.js`, and record where the cliff actually is against the paper number. Then run it against two API copies behind the gateway and watch it move.
3. Add the gateway shedder, and run `spike.js` with it off, then on.
4. Plant the held-connection bug behind a 1-in-1,000 random error on a throwaway route, and run `soak.js` for an hour to watch the pool idle count fall. Then fix it by querying through the pool and letting the connection drop.
5. Run `chat.js` against two API copies.

**Done when** `RESULTS.md` has the paper capacities next to the measured ones; with shedding on, the spike's refused requests are all fast 503s and the p95 is back to normal within 10 seconds; the planted leak shows in the soak graphs and is gone after the fix; and the chat test's `chat_delivery_ms` p95 is under 500 ms across two servers.

## Before moving on
<!-- bite: 3133a827-0b68-4823-a940-3598e7fe5461 -->

You know where Mama Put's limits are, what happens past them, and how to make a spike cost one second instead of a minute. And the soak has shown that a test that lasts minutes can pass a system that dies in hours.

But "fast enough" and "reliable enough" are still feelings. Is one failed order in a hundred acceptable? One in a thousand? Observability 3's alert pages someone when errors pass 2% for five minutes, which wakes Kemi for a blip at 3 a.m. and stays quiet through a slow, steady leak of failures all week. What should the target be, and when should someone really be woken?

**Next:** [[backend/frameworks/axum/08-production/088-slos-and-chaos-1|SLOs and Chaos 1: How Reliable Is Reliable Enough]]. Targets in customers' terms, an error budget, and alerts that fire on how fast it's being spent.

## Related
<!-- bite: a64e2560-0b68-4abf-b7bb-ccae99dade87 -->

- [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] in the core: stress, spikes and shedding, measured in a lab
- [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]] in the core: soaks, token pools and 500 WebSockets
- [[backend/frameworks/axum/08-production/086-load-testing-1|Previous: Load Testing 1]]

## About this lesson
<!-- bite: 24ee21fe-9b6c-4838-8584-1db93f7bb6e2 -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/080-load-testing-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/086-load-testing-1|Load Testing 1]] (capacity is cores ÷ time, because argon2 runs on Tokio's blocking pool whose threads vastly outnumber cores — same cliff numbers, different mechanism, no `UV_THREADPOOL_SIZE`; shedding lives in the gateway with a `Drop`-guard slot, shared across API copies, exempting the kitchen stream and `/v2/chat`; there is no Node event loop to watch, CPU saturation takes its place; the soak leak is a connection *held* in a map, since sqlx returns connections on drop), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 87, part 2 of 2 on load testing, in [[backend/frameworks/axum/index|Axum]]. Covers capacity as workers ÷ time each job holds one (argon2 CPU on 4 cores, the Postgres pool), a stepped stress test on signups and logins and the cliff past capacity, a breakpoint test with `abortOnFail`, queueing versus shedding in a spike, a gateway shedder answering 503 with `Retry-After` whose slots are returned by `Drop`, an 8-hour soak and what to watch, a pool leak from a held connection, and a WebSocket test of 500 rider chats across two servers. Written against k6 1.x; not run yet, so the 50 ms hash and the 200-a-second breakpoint are assumptions for the arithmetic, to be replaced by measured numbers.
