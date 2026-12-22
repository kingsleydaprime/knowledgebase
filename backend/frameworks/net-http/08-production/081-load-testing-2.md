---
id: 7d4eebe0-5453-46a7-b6b7-9cbc43a0652b
---

# Load Testing 2: Stress, Spikes, Soaks and WebSockets

**A stress test raises the load past normal, step by step, to see what gives first and how.**

## Before you start
<!-- bite: 9d255003-8fd7-4851-bb97-e335d9ccea26 -->

You should have:

1. The k6 set-up, the visit script and the lunch rush from [[backend/frameworks/net-http/08-production/080-load-testing-1|Load Testing 1]].
2. CPU saturation and profiles from [[backend/frameworks/net-http/08-production/079-profiling|Profiling]], and the rider chat from [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|WebSockets 2]].

The ideas are taught in the core's [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] and [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run stress and breakpoint tests, and explain why latency climbs without limit past capacity.
2. Work out a capacity from how many cores there are and how long each job holds one.
3. Shed load on purpose so a spike recovers in seconds instead of minutes.
4. Run a soak test and know what to watch, and load-test the rider chat's WebSockets.

## What stress, spike and soak tests are
<!-- bite: 96f56c4e-dab4-420f-bb03-16ef8f5133e6 -->

The lunch rush passed at 40 visits a second. But the radio mention will bring hundreds of new customers in one minute, all signing up at once, and the rider chat has never had more than a dozen conversations open. Where is Mama Put's limit, what happens past it, and what breaks only after hours? **A spike test jumps to a very high load all at once, to see whether the system survives and how quickly it recovers. A soak test runs an ordinary load for hours, to catch the problems that grow slowly.** Together they answer three questions the lunch rush can't: where is the edge, what happens at the edge, and what happens over time.

This is part 2 of 2 on load testing. It uses the same environment, fakes and visit script as part 1.

## Where we stopped
<!-- bite: 41038e3b-d13e-4662-b5c3-62b05542e8b8 -->

Load Testing 1 gave Mama Put a smoke test and a lunch rush that pass at 40 visits a second, with the results written down. Its visits used 50 customers who logged in once, in `setup()`. The radio mention won't look like that: most of those listeners have never used Mama Put. They'll **sign up and log in**, and [[backend/frameworks/net-http/04-who-can-do-what/026-authentication-1|Authentication 1]]' argon2 makes each of those deliberately expensive.

## Think of it like this
<!-- bite: b7e532b4-e78c-4c59-bf26-e0644bc99bbb -->

A danfo bus holds 18 people. At 17 passengers everyone sits, and the bus moves at its normal speed. At 25, it doesn't get a little slower: 7 people stand at the bus stop, and the next bus is 10 minutes away. At 40, the bus stop has a crowd that grows every minute, and someone arriving now will wait an hour.

Past capacity, a queue doesn't grow a little. It grows **every second**, by however many more arrive than leave. That's why systems seem fine right up to a point, and then fall off a cliff.

**Where the picture stops working.** People at a bus stop give up and walk. Requests in a queue wait until they time out, still holding goroutines and memory, and the client often retries, adding one more to the crowd. Step 4's shedding is the conductor telling people at once that this bus is full.

## Terms used in this lesson
<!-- bite: 9945793d-e4a8-4b19-8064-93cdd48ad070 -->

1. **Capacity**: This is the most work per second the system can finish. Past it, work arrives faster than it leaves.
2. **Bottleneck**: This is the one part that reaches its capacity first and so sets the capacity of the whole.
3. **Core**: This is one CPU the scheduler can run a goroutine on. Go runs `GOMAXPROCS` goroutines at once — by default, the machine's CPUs. CPU-bound work (like argon2) is bounded by cores, not by goroutines.
4. **Load shedding**: This means refusing work quickly (`503` with `Retry-After`) when it couldn't be finished in time anyway, so the rest can be served fast.
5. **Breakpoint**: This is the load at which the system stops meeting its thresholds.
6. **Soak**: This is a long test at ordinary load, to find slow growth: leaks, lost connections, full disks.

## Step 1: what logins cost
<!-- bite: ce31e435-314a-4e26-acfc-b0e4eee7b1c9 -->

Start with arithmetic, before any test. Authentication 1's argon2id takes about **50 ms** of CPU per hash at the settings Mama Put ships (19 MiB, 2 passes). In Go it runs on ordinary goroutines — there is no thread pool to size. What bounds it is the cores: with `GOMAXPROCS` at 4, four hashes run at once, so:

```text
capacity = cores ÷ time per hash = 4 ÷ 0.05 s = 80 hashes a second, per API process
```

Every signup and every login is one hash. So one API process can sign up and log in at most about 80 people a second, however fast the rest of the code is. (Memory bounds it too, from the other side: each concurrent hash holds its 19 MiB while it runs, so 80 in flight would be 1.5 GB — the cores will queue long before that at 50 ms a hash.) That number is a guess until it's measured. The stress test measures it.

The same rule works for anything with a fixed number of workers: **capacity = workers ÷ time each job holds one**. The Postgres pool (10 connections), the worker's job concurrency, the notification sender's batch: each has a capacity you can work out on paper first.

## Step 2: a stress test, in steps
<!-- bite: ecd95aa5-f234-4547-b3ff-630525afaad9 -->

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

Each visit makes **two** hashes (signup, then login), so the hash rate is twice the arrival rate. Read the results as hashes per second. (The signup limit and login limit from [[backend/frameworks/net-http/04-who-can-do-what/031-security-1|Security 1]] are per address and per email, and every request here comes from one address with a fresh email: the per-address login limit would stop the test, so the load environment raises it, and says so in `load/README.md`. The per-email limit never bites here — each email is used once.)

## Seeing the cliff
<!-- bite: c4c8cdda-e2b9-457f-aaac-e52bf6b16e59 -->

Hashes per second against the queue, one step at a time, if 4 cores really do 80 a second.

![Stress test on logins, 2 minutes per step: with 4 cores and 50 ms a hash the server does 80 hashes a second; up to 80 nothing queues; at 100 a second 2,400 are waiting after the step; at 120 the queue carries on growing to 7,200, and the newest login waits 90 s](../../../images/nh-stress-steps.svg)

Up to 80 a second: nothing waits, logins take their 50 ms. At 100: 20 more arrive than leave **every second**, so after two minutes 2,400 are waiting — in Go, as goroutines queued for a core, each holding its request and its stack. At 120 the queue carries on from there, and grows by 40 a second, to 7,200. The newest login waits 7,200 ÷ 80 = 90 seconds. Long before that, the phone app has given up, and the customer has tapped "Log in" again.

There's no "a bit slow" in between. Under capacity, fine; over it, the wait grows for as long as the overload lasts. Your measured cliff will be where your hashes really are, which is the point of running it.

What to do about it:

1. **Give the process the cores you have.** Go defaults `GOMAXPROCS` to the machine's CPUs, but inside a CPU-limited container `NumCPU` reports the host's, not your share. Set `GOMAXPROCS` explicitly in the environment to the cores the container is given. More goroutines than cores doesn't help CPU work like argon2.
2. **Run more copies of the API** behind the gateway. Each has its own cores. (Scaling Out, in [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]], makes this real.)
3. **Never weaken the hash to go faster.** The cost is what protects passwords (Authentication 1).
4. **Refuse quickly when full**, so the queue can't grow without limit. That's step 4.

## Step 3: the breakpoint
<!-- bite: 115eeda9-6679-4c1c-8503-c7205d777836 -->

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

`abortOnFail` stops the test the moment a threshold breaks; the time it stopped tells you the rate. Write it in `RESULTS.md` along with **what broke first**: was it CPU saturation (Profiling), the pool's waiting, Postgres, or Redis? That's your bottleneck, and the next thing to fix or scale. For the rest of this lesson, say Mama Put's breakpoint is **200 requests a second** per API copy.

## Step 4: surviving a spike
<!-- bite: 63b73d0e-a04a-448f-b5a5-bdc3665d2636 -->

The radio mention: for 30 seconds, 400 requests a second, against a capacity of 200. What happens next depends on one decision: **queue everything**, or **refuse what can't be done in time**.

![A promotion brings 400 requests a second for 30 s to a server that does 200: queued, 6,000 are waiting at the end, the last waited 30 s, and it takes 37.5 s more to recover at 40 a second; shedding at 1 s of queue keeps 200 waiting, refuses 5,800 at once with 503 and Retry-After, and recovers in 1.25 s](../../../images/nh-spike.svg)

Queuing everything feels kinder, and it's worse. Every request in that queue waits up to 30 seconds, most of the customers have given up by then (and their phones retried, adding to the queue), and even after the spike ends, normal customers wait over half a minute more while the backlog drains.

Shedding keeps the queue short: whatever can be served within about a second is served fast; the rest get an immediate `503 Service Unavailable` with `Retry-After: 2`, which the phone app shows as "Busy, trying again…" and retries with jitter. The system is back to normal 1.25 seconds after the spike.

Mama Put sheds in two places, `internal/httpx/overload.go`. First, a ninth error kind (appended at the end, so the existing kinds' numbers don't move — the same trick [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]] used for `TooLarge`), and its status:

```go
// internal/apperr/errors.go
const (
	Internal Kind = iota
	Invalid
	Unauthenticated
	Forbidden
	NotFound
	Conflict
	RuleBroken
	TooManyRequests
	TooLarge
	Unavailable // NEW: shed load, politely and fast
)

// internal/httpx/errors.go, statusFor:
apperr.Unavailable: http.StatusServiceUnavailable,

var ErrTooBusy = apperr.New(apperr.Unavailable, "too-busy",
	"Mama Put is busy just now. Please try again in a moment.")
```

Then the shedder itself, a middleware in the `func(Handler) Handler` shape from [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]:

```go
type Shedder struct {
	max      int64
	inFlight atomic.Int64
	shed     *prometheus.CounterVec
}

func (s *Shedder) Wrap(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if s.inFlight.Load() >= s.max {
			s.shed.WithLabelValues("login").Inc() // a counter, so you can see it happen
			w.Header().Set("Retry-After", "2")
			WriteError(w, r, ErrTooBusy)          // 503 problem details, Errors 2's shape
			return
		}
		s.inFlight.Add(1)
		defer s.inFlight.Add(-1)                   // runs on success, error, and hang-up alike
		next.ServeHTTP(w, r)
	})
}
```

1. **Logins and signups**: at most 80 in progress, about a second's worth at capacity. The 81st gets a 503 at once instead of a 90-second wait. In `run`, the auth mux registers them wrapped: `mux.Handle("POST /v2/auth/login", loginShedder.Wrap(handler))`.
2. **Everything else**: a second shedder around the whole mux, at 200 in flight (about a second of queue at capacity), except the kitchen stream and the rider chat, which must keep working — those two routes are registered outside it, since a stream is one long request, not one more in the queue.

The `defer` is the Go form of Express's `res.on("close")`: it runs however the handler ends — success, error, or the client hanging up first (the handler sees its context cancelled and returns). A counter put back only on a finished write would leak a slot on every hang-up, until the route refused everyone.

Then run the spike, `load/spike.js`: 40 visits a second for 2 minutes, 400 for 30 seconds, back to 40 for 3 minutes. Pass means: the p95 for the visits that weren't shed is under its threshold during the spike, every refused request was a fast `503` (not a timeout), and the p95 is back to normal within 10 seconds of the spike ending.

## Step 5: a soak
<!-- bite: 7d414588-daed-490c-b525-1b96f77d47b5 -->

Some bugs need hours. Here's one: a new route was written without [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]' rule — every `Acquire` has its `Release`:

```go
conn, err := s.pool.Acquire(ctx)
if err != nil {
	return err
}
if _, err := conn.Exec(ctx, UPDATE_STOCK, dishID, quantity); err != nil {
	return err // conn never released: gone from the pool for good
}
conn.Release() // never reached when the line above returns
```

When the update fails, `Release` never runs, and that connection is counted in use forever. If it happens once in 50,000 requests, a 10-minute test never sees it:

![One connection lost in every 50,000 requests, at 20 requests a second: a 10-minute test loses 0.24 of a connection and passes; an 8-hour soak empties the pool of 10 after about 6.9 hours](../../../images/nh-soak-pool.svg)

20 requests a second is 72,000 an hour, so 1.44 connections lost an hour. The pool of 10 is empty after about 6.9 hours, and from then on **every** request waits for a connection that never comes. In production that's Tuesday afternoon, after Monday morning's deploy.

The soak test is the lunch-rush visit at `constant-arrival-rate`, 20 a second, for **8 hours**, overnight. Watch the things that grow:

1. **The heap's floor** (Profiling), not its peaks, and `go_goroutines` — a line that only goes up is a leak.
2. **The pool**: acquired connections against `MaxConns`, and empty acquires. Total should stay at 10 and waits at 0.
3. **Redis memory** (`used_memory` from `redis-cli info memory`), for keys written without an expiry.
4. **Table sizes**: `idempotency_keys`, `outbox`, `sent_notifications`. Anything without a cleanup job grows forever.
5. **Disk**: logs and Docker's own files.
6. **Open connections**: `pg_stat_activity` count, open sockets.

A soak **passes** when the graph of each of those is flat at the end. The fix for this one is the rule from Data with PostgreSQL 2: `defer conn.Release()` on the line after `Acquire`, so every path out gives the connection back — or don't `Acquire` at all, and let `pool.Exec`/`pool.Query` take and return it for you.

## Step 6: WebSockets under load
<!-- bite: b5dd8ae3-9e6f-465a-a002-93f9db73ad59 -->

The rider chat ([[backend/frameworks/net-http/05-what-real-products-need/051-websockets-1|WebSockets 1]]) is a different kind of load: few requests, many **open connections**, and messages that must arrive quickly. The test, `load/chat.js`, uses k6's WebSockets module. Every pair of virtual users shares one chat: even numbers play the customer, odd ones the rider:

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

(`senderVu` isn't a real field: in your version, compare the sender's user id with this VU's.) Run it against **two** API copies behind the gateway, so half the chats have the customer on one server and the rider on the other, and [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|WebSockets 2]]' Redis channel has to carry them. Watch Redis's CPU and the writer-queue drops from WebSockets 2's backpressure (typing dropped past 64 KiB, sockets closed 1013 past 1 MiB), and run it once with a few VUs that never read (pause `onmessage`), to see slow phones get dropped instead of slowing everyone.

## The Go in this lesson
<!-- bite: ad241217-35f1-4377-bb80-5d727216fcda -->

1. **`atomic.Int64`**: `Add`, `Load`, `CompareAndSwap` — a counter many goroutines can touch without a lock. The shedder's in-flight count and Profiling's one-profile-at-a-time guard are both this.
2. **`defer s.inFlight.Add(-1)`**: runs however the handler returns, including when the client hangs up and the handler exits on its cancelled context. That is what makes a slot impossible to leak.
3. **`sync` in the pool, not in our code**: `pgxpool` connections are safe for concurrent use; the leak in step 5 is not a race, it's a missing `Release` — the race detector can't see it, the soak can.

## Your project so far
<!-- bite: 16eb67d1-c6b1-4dd5-9d96-a07145b6c020 -->

```text
mama-put/
├── load/
│   ├── stress-logins.js                 ← NEW: signups and logins, 20 → 120 a second in steps
│   ├── breakpoint.js                    ← NEW: climbs until a threshold aborts it
│   ├── spike.js                         ← NEW: 40 → 400 → 40 visits a second
│   ├── soak.js                          ← NEW: 20 a second for 8 hours
│   ├── chat.js                          ← NEW: 500 rider chats over WebSockets
│   └── RESULTS.md                       ← capacity, breakpoint and what broke first
└── internal/
    ├── apperr/errors.go                 ← Unavailable kind appended
    ├── httpx/
    │   ├── errors.go                    ← statusFor: Unavailable → 503
    │   └── overload.go                  ← NEW: Shedder (login/signup at 80, everything else at 200)
    └── auth/                            ← login and signup wrapped in the shedder
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b70791e3-19a7-4a9c-bc98-4f0a1b928d0c -->

1. **Expecting a gentle slowdown.** Past capacity, the queue grows every second. Find the cliff before your customers do.
2. **Queuing everything in a spike.** A long queue means everyone waits, then everyone retries. Refuse quickly what you can't serve in time.
3. **Weakening the password hash to pass a stress test.** Add cores, copies and shedding instead.
4. **Only short tests.** Leaks and lost connections need hours. Soak overnight before a big day.
5. **Testing WebSockets with HTTP tools.** Open connections and message delivery need their own test and their own metric.
6. **Spawning goroutines to fix CPU.** Past `GOMAXPROCS`, more goroutines are just a longer queue with more stacks.

## Check your understanding
<!-- bite: e5374a19-4629-4f73-831e-cd53f00513df -->

Try each one before you open the answer.

1. <!-- q: mcq id="3ec967c4" -->
   The notification sender has 5 workers, and each message keeps one busy for 250 ms while it waits for the SMS provider. What is its capacity?

   - [x] 20 messages a second
   - [ ] 5 messages a second
   - [ ] 1.25 messages a second
   - [ ] 250 messages a second

   <details><summary>Answer</summary>

   Capacity = workers ÷ time each job holds one = 5 ÷ 0.25 s = 20 messages a second. The same arithmetic with cores instead of workers gives the login capacity.

   </details>

2. <!-- q: mcq id="561116b0" -->
   A server can do 150 requests a second. For 40 seconds, 190 a second arrive, and nothing is refused. How many are waiting at the end, and how long does the newest wait?

   - [x] 1,600 waiting; the newest waits about 10.7 s
   - [ ] 40 waiting; the newest waits about 0.3 s
   - [ ] 7,600 waiting; the newest waits about 51 s
   - [ ] None: the server slows down instead

   <details><summary>Answer</summary>

   40 more arrive than leave every second (190 − 150), for 40 seconds: 1,600 waiting. At 150 a second, the newest waits 1,600 ÷ 150 ≈ 10.7 s.

   </details>

3. <!-- q: open id="c744878c" -->
   A spike brings 300 requests a second for 20 seconds to a server that does 200. Afterwards traffic is back to 50 a second. Without shedding, how long does recovery take after the spike ends? With shedding that keeps at most 200 waiting, how long?

   <details><summary>Answer</summary>

   Without shedding: (300 − 200) × 20 = 2,000 waiting; the server clears 200 − 50 = 150 a second of backlog, so 2,000 ÷ 150 ≈ 13.3 s. With shedding: at most 200 waiting, so 200 ÷ 150 ≈ 1.3 s, and the 1,800 others were told 503 straight away.

   </details>

4. <!-- q: mcq id="4dfb18ac" -->
   A bug loses one pool connection every 40,000 requests. The pool has 10 connections and the API gets 25 requests a second. About when does the pool run dry?

   - [x] After about 4.4 hours
   - [ ] After about 26 minutes
   - [ ] After about 44 hours
   - [ ] Never: the pool makes new connections

   <details><summary>Answer</summary>

   25 × 3,600 = 90,000 requests an hour, so 90,000 ÷ 40,000 = 2.25 connections lost an hour; 10 ÷ 2.25 ≈ 4.4 hours. A connection that was never released is still counted as in use, so the pool doesn't replace it.

   </details>

5. <!-- q: open id="98685c92" -->
   Why does the shedder put its counter back in a `defer`, instead of when the response is written?

   <details><summary>Answer</summary>

   A `defer` runs however the handler returns — success, error, or the client hanging up first (the handler then exits on its cancelled context). Putting the counter back only after a successful write would leak a slot on every hang-up, so after enough dropped phones the route would refuse everyone, forever, while doing no work at all.

   </details>

## Practice
<!-- bite: 0184a6d2-205b-46cd-9887-dbd05b82c513 -->

1. Work out on paper the capacity of the login cores, the Postgres pool and the notification sender, and write the numbers in `RESULTS.md`.
2. Run `stress-logins.js` with `GOMAXPROCS` at 2, then at the number of your CPUs, and record where the cliff moves. (Measure the real hash time first, with one timed login in a Go test; redo the arithmetic with it.)
3. Add the `Shedder` and the `Unavailable` kind, and run `spike.js` with shedding off, then on.
4. Plant the missing-`Release` bug behind a 1-in-1,000 random error, and run `soak.js` for an hour to watch the pool drain. Then fix it with `defer conn.Release()`.
5. Run `chat.js` against two API copies.

**Done when** `RESULTS.md` has the paper capacities next to the measured ones; with shedding on, the spike's refused requests are all fast 503s and the p95 is back to normal within 10 seconds; the planted leak shows in the soak graphs and is gone after the fix; and the chat test's `chat_delivery_ms` p95 is under 500 ms across two servers.

## Before moving on
<!-- bite: 3919fc60-bc44-4bb3-9a63-6ea5c7115ce4 -->

You know where Mama Put's limits are, what happens past them, and how to make a spike cost one second instead of a minute. And the soak has shown that a test that lasts minutes can pass a system that dies in hours.

But "fast enough" and "reliable enough" are still feelings. Is one failed order in a hundred acceptable? One in a thousand? Observability 3's alert pages someone when errors pass 2% for five minutes, which wakes Kemi for a blip at 3 a.m. and stays quiet through a slow, steady leak of failures all week. What should the target be, and when should someone really be woken?

**Next:** [[backend/frameworks/net-http/08-production/082-slos-and-chaos-1|SLOs and Chaos 1: How Reliable Is Reliable Enough]]. Targets in customers' terms, an error budget, and alerts that fire on how fast it's being spent.

## Related
<!-- bite: 5076c319-dcea-4a54-b2a4-72e17d30196b -->

- [[backend/15-testing-and-hardening/05-load-testing-2/index|Load Testing 2]] in the core: stress, spikes and shedding, measured in a lab
- [[backend/15-testing-and-hardening/06-load-testing-3/index|Load Testing 3]] in the core: soaks, token pools and 500 WebSockets
- [[backend/frameworks/net-http/08-production/080-load-testing-1|Previous: Load Testing 1]]
- [[backend/frameworks/express/08-production/080-load-testing-2|The same lesson in Express]] — `UV_THREADPOOL_SIZE`, `limitConcurrent`, and a pool leak where pgx has `Release`

## About this lesson
<!-- bite: db47225f-f6b3-4912-b049-d09acc1e76a8 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 81, part 2 of 2 on load testing, in [[backend/frameworks/net-http/index|net/http]]. Covers capacity as cores ÷ time each job holds one (argon2 on goroutines, the Postgres pool), a stepped stress test on signups and logins and the cliff past capacity, `GOMAXPROCS`, a breakpoint test with `abortOnFail`, queueing versus shedding in a spike, a `Shedder` middleware (a `defer` giving the slot back on every exit) answering 503 with `Retry-After` via a new `Unavailable` error kind, an 8-hour soak and what to watch, a pool leak from a missing `Release`, and a WebSocket test of 500 rider chats across two servers. Written against k6 1.x; not run yet, so the 50 ms hash and the 200-a-second breakpoint are assumptions for the arithmetic, to be replaced by measured numbers.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/08-production/080-load-testing-2|Load Testing 2 in Express]], with cores and `GOMAXPROCS` in place of the thread pool, and pgxpool's `Acquire`/`Release` in place of `client.release()`.
