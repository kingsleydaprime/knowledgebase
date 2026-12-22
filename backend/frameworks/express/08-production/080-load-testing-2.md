---
id: 880e383a-4387-4b78-935c-b5fef7717cab
---

# Load Testing 2: Stress, Spikes, Soaks and WebSockets

**A stress test raises the load past normal, step by step, to see what gives first and how.**

## Before you start
<!-- bite: d102a799-2ab1-4a0a-ba5b-dcb0f75a0442 -->

You should have the k6 set-up, the visit script and the lunch rush from [[backend/frameworks/express/08-production/079-load-testing-1|Load Testing 1]], event loop delay from [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|Profiling and the Event Loop]], and the rider chat from [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|WebSockets 2]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] and [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run stress and breakpoint tests, and explain why latency climbs without limit past capacity.
2. Work out a capacity from how many workers there are and how long each job holds one.
3. Shed load on purpose so a spike recovers in seconds instead of minutes.
4. Run a soak test and know what to watch, and load-test the rider chat's WebSockets.

## What stress, spike and soak tests are
<!-- bite: b585b014-8992-43a4-93b7-4f32f5c9c974 -->

The lunch rush passed at 40 visits a second. But the radio mention will bring hundreds of new customers in one minute, all signing up at once, and the rider chat has never had more than a dozen conversations open. Where is Mama Put's limit, what happens past it, and what breaks only after hours? **A spike test jumps to a very high load all at once, to see whether the system survives and how quickly it recovers. A soak test runs an ordinary load for hours, to catch the problems that grow slowly.** Together they answer three questions the lunch rush can't: where is the edge, what happens at the edge, and what happens over time.

This is part 2 of 2 on load testing. It uses the same environment, fakes and visit script as part 1.

## Where we stopped
<!-- bite: 0a8a4a76-9d5d-4519-9e5e-4869fdb7ca12 -->

Load Testing 1 gave Mama Put a smoke test and a lunch rush that pass at 40 visits a second, with the results written down. Its visits used 50 customers who logged in once, in `setup()`. The radio mention won't look like that: most of those listeners have never used Mama Put. They'll **sign up and log in**, and Authentication 1's argon2 makes each of those deliberately expensive.

## Think of it like this
<!-- bite: 9db9ec65-805e-4918-be0e-f91559c3eee0 -->

A danfo bus holds 18 people. At 17 passengers everyone sits, and the bus moves at its normal speed. At 25, it doesn't get a little slower: 7 people stand at the bus stop, and the next bus is 10 minutes away. At 40, the bus stop has a crowd that grows every minute, and someone arriving now will wait an hour.

Past capacity, a queue doesn't grow a little. It grows **every second**, by however many more arrive than leave. That's why systems seem fine right up to a point, and then fall off a cliff.

**Where the picture stops working.** People at a bus stop give up and walk. Requests in a queue wait until they time out, still taking memory, and the client often retries, adding one more to the crowd. Step 4's shedding is the conductor telling people at once that this bus is full.

## Terms used in this lesson
<!-- bite: 12a524a3-c674-4f83-bc03-f3949c1b951f -->

1. **Capacity**: This is the most work per second the system can finish. Past it, work arrives faster than it leaves.
2. **Bottleneck**: This is the one part that reaches its capacity first and so sets the capacity of the whole.
3. **Thread pool**: This is Node's small set of background threads (4 by default) for work like argon2 hashing, outside the event loop.
4. **Load shedding**: This means refusing work quickly (`503` with `Retry-After`) when it couldn't be finished in time anyway, so the rest can be served fast.
5. **Breakpoint**: This is the load at which the system stops meeting its thresholds.
6. **Soak**: This is a long test at ordinary load, to find slow growth: leaks, lost connections, full disks.

## Step 1: what logins cost
<!-- bite: 1790dc44-0199-4343-a32e-9dc1c35dd71d -->

Start with arithmetic, before any test. Authentication 1's argon2id takes about **50 ms** of CPU per hash. It doesn't run on the event loop: it runs on Node's **thread pool**, which has **4 threads** unless you change it. So:

```text
capacity = threads ÷ time per job = 4 ÷ 0.05 s = 80 hashes a second, per API process
```

Every signup and every login is one hash. So one API process can sign up and log in at most about 80 people a second, however fast the rest of the code is. That number is a guess until it's measured. The stress test measures it.

The same rule works for anything with a fixed number of workers: **capacity = workers ÷ time each job holds one**. The Postgres pool (10 connections), the BullMQ worker's concurrency, the notification sender's batch: each has a capacity you can work out on paper first.

## Step 2: a stress test, in steps
<!-- bite: dd67efaa-bb45-4aae-a70f-b7f7a3b294f5 -->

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

Each visit makes **two** hashes (signup, then login), so the hash rate is twice the arrival rate. Read the results as hashes per second. (The signup limit and login limit from Security 1 are per address, and every request here comes from one address: this test runs with those limits raised in the load environment, and says so in `load/README.md`.)

## Seeing the cliff
<!-- bite: 1dbafc39-2bab-4907-ae4d-af6a498691c3 -->

Hashes per second against the queue, one step at a time, if the thread pool really does 80 a second.

![Stress test on logins, 2 minutes per step: with 4 threads and 50 ms a hash the server does 80 a second; up to 80 nothing queues; at 100 a second 2,400 are waiting after the step; at 120 the queue carries on growing to 7,200, and the newest login waits 90 s](../../../images/ex-stress-steps.svg)

Up to 80 a second: nothing waits, logins take their 50 ms. At 100: 20 more arrive than leave **every second**, so after two minutes 2,400 are waiting. At 120 the queue carries on from there, and grows by 40 a second, to 7,200. The newest login waits 7,200 ÷ 80 = 90 seconds. Long before that, the phone app has given up, and the customer has tapped "Log in" again.

There's no "a bit slow" in between. Under capacity, fine; over it, the wait grows for as long as the overload lasts. Your measured cliff will be where your hashes really are, which is the point of running it.

What to do about it:

1. **Give the pool as many threads as there are CPU cores**: `UV_THREADPOOL_SIZE=8` on an 8-core machine (it must be set before Node starts, in the environment). More threads than cores doesn't help CPU work like argon2.
2. **Run more copies of the API** behind the gateway. Each has its own pool.
3. **Never weaken the hash to go faster.** The cost is what protects passwords (Authentication 1).
4. **Refuse quickly when full**, so the queue can't grow without limit. That's step 4.

## Step 3: the breakpoint
<!-- bite: b8926e08-36df-4e8c-ac37-c903bfcc572c -->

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

`abortOnFail` stops the test the moment a threshold breaks; the time it stopped tells you the rate. Write it in `RESULTS.md` along with **what broke first**: was it the event loop delay, the pool's waiting count, Postgres, or Redis? That's your bottleneck, and the next thing to fix or scale. For the rest of this lesson, say Mama Put's breakpoint is **200 requests a second** per API copy.

## Step 4: surviving a spike
<!-- bite: 1b178bab-e8d3-47ca-a31b-d4e3d787ee2d -->

The radio mention: for 30 seconds, 400 requests a second, against a capacity of 200. What happens next depends on one decision: **queue everything**, or **refuse what can't be done in time**.

![A promotion brings 400 requests a second for 30 s to a server that does 200: queued, 6,000 are waiting at the end, the last waited 30 s, and it takes 37.5 s more to recover at 40 a second; shedding at 1 s of queue keeps 200 waiting, refuses 5,800 at once with 503 and Retry-After, and recovers in 1.25 s](../../../images/ex-spike.svg)

Queuing everything feels kinder, and it's worse. Every request in that queue waits up to 30 seconds, most of the customers have given up by then (and their phones retried, adding to the queue), and even after the spike ends, normal customers wait over half a minute more while the backlog drains.

Shedding keeps the queue short: whatever can be served within about a second is served fast; the rest get an immediate `503 Service Unavailable` with `Retry-After: 2`, which the phone app shows as "Busy, trying again…" and retries with jitter. The system is back to normal 1.25 seconds after the spike.

Mama Put sheds in two places, `api/src/shared/overload.ts`:

```ts
export function limitConcurrent(name: string, max: number) {
  let inFlight = 0;
  return (req: Request, res: Response, next: NextFunction) => {
    if (inFlight >= max) {
      shedTotal.inc({ name });                              // a counter, so you can see it happen
      res.set("Retry-After", "2");
      return next(tooBusy());                                // 503 problem details, Errors and Structured Responses 1's shape
    }
    inFlight++;
    res.on("close", () => inFlight--);
    next();
  };
}

// auth.routes.ts: about one second's worth of hashing
router.post("/login", loginLimit, limitConcurrent("login", 80), ...);
router.post("/signup", limitConcurrent("signup", 80), ...);
```

1. **Logins and signups**: at most 80 in progress, about a second's worth for 4 threads. The 81st gets a 503 at once instead of a 90-second wait.
2. **Everything else**: a middleware early in `app.ts` checks the event loop delay from the Profiling lesson. While it's over 200 ms, new requests get the same 503, except the kitchen stream and the rider chat, which must keep working.

Then run the spike, `load/spike.js`: 40 visits a second for 2 minutes, 400 for 30 seconds, back to 40 for 3 minutes. Pass means: the p95 for the visits that weren't shed is under its threshold during the spike, every refused request was a fast `503` (not a timeout), and the p95 is back to normal within 10 seconds of the spike ending.

## Step 5: a soak
<!-- bite: a6cba9b6-47df-4de0-b437-955f927f56c5 -->

Some bugs need hours. Here's one: a new route was written without Data with PostgreSQL 3's `inTransaction` helper:

```ts
const client = await pool.connect();
await client.query("BEGIN");
await client.query(UPDATE_STOCK, [dishId, quantity]);   // throws once in a while (a cancelled statement)
await client.query("COMMIT");
client.release();                                         // never reached when the line above throws
```

When the update throws, `release()` never runs, and that connection is gone from the pool for good. If it happens once in 50,000 requests, a 10-minute test never sees it:

![One connection lost in every 50,000 requests, at 20 requests a second: a 10-minute test loses 0.24 of a connection and passes; an 8-hour soak empties the pool of 10 after about 6.9 hours](../../../images/ex-soak-pool.svg)

20 requests a second is 72,000 an hour, so 1.44 connections lost an hour. The pool of 10 is empty after about 6.9 hours, and from then on **every** request waits for a connection that never comes. In production that's Tuesday afternoon, after Monday morning's deploy.

The soak test is the lunch-rush visit at `constant-arrival-rate`, 20 a second, for **8 hours**, overnight. Watch the things that grow:

1. **The heap's floor** (Profiling), not its peaks.
2. **The pool**: `pg_pool_total`, `pg_pool_idle`, `pg_pool_waiting`. Total should stay at 10 and waiting at 0.
3. **Redis memory** (`used_memory` from `redis-cli info memory`), for keys written without an expiry.
4. **Table sizes**: `idempotency_keys`, `outbox`, `deliveries`. Anything without a cleanup job grows forever.
5. **Disk**: logs and Docker's own files.
6. **Open connections**: `pg_stat_activity` count, open sockets.

A soak **passes** when the graph of each of those is flat at the end. The fix for this one is the rule from Data with PostgreSQL 3: every transaction goes through `inTransaction`, whose `finally` always releases.

## Step 6: WebSockets under load
<!-- bite: f68dbae3-7ac1-4519-b19c-32717b7755b9 -->

The rider chat (WebSockets 1) is a different kind of load: few requests, many **open connections**, and messages that must arrive quickly. The test, `load/chat.js`, uses k6's WebSockets module. Every pair of virtual users shares one chat: even numbers play the customer, odd ones the rider:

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
  const ticket = getTicket(__VU, chatId);                    // WebSockets 1: a short-lived ticket over HTTP first
  const ws = new WebSocket(`${__ENV.WS_URL}/ws?ticket=${ticket}`);

  ws.onopen = () => {
    ws.send(JSON.stringify({ type: "chat:join", chatId }));
    ws.setInterval(() => ws.send(JSON.stringify({
      type: "chat:send", chatId, clientId: `${__VU}-${Date.now()}`, body: `sent:${Date.now()}`,
    })), 10_000);
  };
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.type === "chat:message" && m.senderVu !== __VU) {
      delivery.add(Date.now() - Number(m.body.split(":")[1]));   // the same machine's clock, so this is fair
    }
  };
  ws.setTimeout(() => ws.close(), 9 * 60 * 1000);
}
```

(`senderVu` isn't a real field: in your version, compare the sender's user id with this VU's.) Run it against **two** API copies behind the gateway, so half the chats have the customer on one server and the rider on the other, and WebSockets 2's Redis channel has to carry them. Watch Redis's CPU and the `bufferedAmount` drops from WebSockets 2's backpressure, and run it once with a few VUs that never read (pause `onmessage`), to see slow phones get dropped instead of slowing everyone.

## The TypeScript in this lesson
<!-- bite: 27d9f8de-840c-4bc3-8b87-e2570106ebf5 -->

1. **`let inFlight = 0` inside `limitConcurrent`**: each call makes a new middleware with its own counter, kept alive by the closure. Login and signup each get their own.
2. **`res.on("close", ...)`**: `close` fires when the response is finished *or* the client hung up, so the counter always goes back down. `finish` alone would miss hang-ups and leak slots.
3. **`return next(tooBusy())`**: passing an error to `next` sends it to Errors and Structured Responses 2's error handler, so a 503 has the same problem-details shape as every other error.

## Your project so far
<!-- bite: d5ed062c-7ce8-4bfa-8d8e-8291e82fe73f -->

```text
mama-put/
├── load/
│   ├── stress-logins.js                 ← NEW: signups and logins, 20 → 120 a second in steps
│   ├── breakpoint.js                    ← NEW: climbs until a threshold aborts it
│   ├── spike.js                         ← NEW: 40 → 400 → 40 visits a second
│   ├── soak.js                          ← NEW: 20 a second for 8 hours
│   ├── chat.js                          ← NEW: 500 rider chats over WebSockets
│   └── RESULTS.md                       ← capacity, breakpoint and what broke first
└── api/src/
    ├── shared/overload.ts               ← NEW: limitConcurrent, the loop-delay shedder, shed_total
    ├── auth/auth.routes.ts              ← login and signup limited to 80 in progress
    └── app.ts                           ← sheds new requests while loop delay > 200 ms
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 1639815b-05ce-4835-bb29-5b468652edd3 -->

1. **Expecting a gentle slowdown.** Past capacity, the queue grows every second. Find the cliff before your customers do.
2. **Queuing everything in a spike.** A long queue means everyone waits, then everyone retries. Refuse quickly what you can't serve in time.
3. **Weakening the password hash to pass a stress test.** Add threads, copies and shedding instead.
4. **Only short tests.** Leaks and lost connections need hours. Soak overnight before a big day.
5. **Testing WebSockets with HTTP tools.** Open connections and message delivery need their own test and their own metric.

## Check your understanding
<!-- bite: 6a34410c-0674-426e-a6cd-8cb6942223b8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6a0957cd" -->
   The notification sender has 5 workers, and each message keeps one busy for 250 ms while it waits for the SMS provider. What is its capacity?

   - [x] 20 messages a second
   - [ ] 5 messages a second
   - [ ] 1.25 messages a second
   - [ ] 250 messages a second

   <details><summary>Answer</summary>

   Capacity = workers ÷ time each job holds one = 5 ÷ 0.25 s = 20 messages a second.

   </details>

2. <!-- q: mcq id="52e73bfb" -->
   A server can do 150 requests a second. For 40 seconds, 190 a second arrive, and nothing is refused. How many are waiting at the end, and how long does the newest wait?

   - [x] 1,600 waiting; the newest waits about 10.7 s
   - [ ] 40 waiting; the newest waits about 0.3 s
   - [ ] 7,600 waiting; the newest waits about 51 s
   - [ ] None: the server slows down instead

   <details><summary>Answer</summary>

   40 more arrive than leave every second (190 − 150), for 40 seconds: 1,600 waiting. At 150 a second, the newest waits 1,600 ÷ 150 ≈ 10.7 s.

   </details>

3. <!-- q: open id="a3b1dda2" -->
   A spike brings 300 requests a second for 20 seconds to a server that does 200. Afterwards traffic is back to 50 a second. Without shedding, how long does recovery take after the spike ends? With shedding that keeps at most 200 waiting, how long?

   <details><summary>Answer</summary>

   Without shedding: (300 − 200) × 20 = 2,000 waiting; the server clears 200 − 50 = 150 a second of backlog, so 2,000 ÷ 150 ≈ 13.3 s. With shedding: at most 200 waiting, so 200 ÷ 150 ≈ 1.3 s, and the 1,800 others were told 503 straight away.

   </details>

4. <!-- q: mcq id="a13753ae" -->
   A bug loses one pool connection every 40,000 requests. The pool has 10 connections and the API gets 25 requests a second. About when does the pool run dry?

   - [x] After about 4.4 hours
   - [ ] After about 26 minutes
   - [ ] After about 44 hours
   - [ ] Never: the pool makes new connections

   <details><summary>Answer</summary>

   25 × 3,600 = 90,000 requests an hour, so 90,000 ÷ 40,000 = 2.25 connections lost an hour; 10 ÷ 2.25 ≈ 4.4 hours. A connection that was never released is still counted as in use, so the pool doesn't replace it.

   </details>

5. <!-- q: open id="f35b583e" -->
   Why does `limitConcurrent` decrease its counter on `close` instead of `finish`?

   <details><summary>Answer</summary>

   `finish` only fires when the response was fully sent. If the client hangs up first, `finish` never fires and the slot would never be given back, so after enough hang-ups the route would refuse everyone. `close` fires in both cases.

   </details>

## Practice
<!-- bite: 78eef426-6809-470d-bbf3-a9039b9728a7 -->

1. Work out on paper the capacity of the login thread pool, the Postgres pool and the notification sender, and write the numbers in `RESULTS.md`.
2. Run `stress-logins.js` with `UV_THREADPOOL_SIZE` at 4, then at the number of your CPU cores, and record where the cliff moves.
3. Add `limitConcurrent` and the loop-delay shedder, and run `spike.js` with them off, then on.
4. Plant the missing-`release` bug behind a 1-in-1,000 random error, and run `soak.js` for an hour to watch `pg_pool_total` fall. Then fix it with `inTransaction`.
5. Run `chat.js` against two API copies.

**Done when** `RESULTS.md` has the paper capacities next to the measured ones; with shedding on, the spike's refused requests are all fast 503s and the p95 is back to normal within 10 seconds; the planted leak shows in the soak graphs and is gone after the fix; and the chat test's `chat_delivery_ms` p95 is under 500 ms across two servers.

## Before moving on
<!-- bite: 817355f9-096c-4437-81c6-f1d4e3b9603f -->

You know where Mama Put's limits are, what happens past them, and how to make a spike cost one second instead of a minute. And the soak has shown that a test that lasts minutes can pass a system that dies in hours.

But "fast enough" and "reliable enough" are still feelings. Is one failed order in a hundred acceptable? One in a thousand? SLOs and Chaos 1's alert pages someone when errors pass 2% for five minutes, which wakes Kemi for a blip at 3 a.m. and stays quiet through a slow, steady leak of failures all week. What should the target be, and when should someone really be woken?

**Next:** [[backend/frameworks/express/08-production/081-slos-and-chaos-1|SLOs and Chaos 1: How Reliable Is Reliable Enough]]. Targets in customers' terms, an error budget, and alerts that fire on how fast it's being spent.

## Related
<!-- bite: f72ca08f-f02e-497a-a801-a7d51763979a -->

- [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] in the core: stress, spikes and shedding, measured in a lab
- [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]] in the core: soaks, token pools and 500 WebSockets
- [[backend/frameworks/express/08-production/079-load-testing-1|Previous: Load Testing 1]]

## About this lesson
<!-- bite: 4106b265-7fbb-4221-bcb8-80e036a09ad7 -->

**Level:** Advanced. Lesson 80, part 2 of 2 on load testing, in [[backend/frameworks/express/index|Express]]. Covers capacity as workers ÷ time each job holds one (argon2 on a 4-thread pool, the Postgres pool), a stepped stress test on signups and logins and the cliff past capacity, `UV_THREADPOOL_SIZE`, a breakpoint test with `abortOnFail`, queueing versus shedding in a spike, `limitConcurrent` and a loop-delay shedder that answer 503 with `Retry-After`, an 8-hour soak and what to watch, a pool leak from a missing `release`, and a WebSocket test of 500 rider chats across two servers. Added on 2026-12-10 as one of the missing Mama Put steps. Written against k6 1.x; not run yet (see the subject's live-run list), so the 50 ms hash and the 200-a-second breakpoint are assumptions for the arithmetic, to be replaced by measured numbers.
