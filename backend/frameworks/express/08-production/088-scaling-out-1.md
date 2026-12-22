---
id: a36eabf6-8732-49d7-a4ef-f8078dc1ac2e
---

# Scaling Out 1: Three Copies Behind the Gateway

**Scaling out means running more copies of the same service and sharing the requests between them, instead of buying a bigger machine for one copy (scaling up).**

## Before you start
<!-- bite: 056a6c9a-b4d2-407f-a8ab-2e2b7f97d0a4 -->

You should have the whole system in Compose from [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], readiness and the polite shutdown from [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], the gateway from [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|API Gateway]], and the breakpoint from [[backend/frameworks/express/08-production/080-load-testing-2|Load Testing 2]].

The ideas are taught in the core's [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]], [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]], [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] and [[backend/11-system-design/05-service-discovery/index|Service Discovery]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run three copies of the API in Compose under one name.
2. Make the gateway find the copies, check their health, and send each request to the least busy one.
3. Explain why "least in flight" beats "take turns" when one copy is sick.
4. Replace the copies one at a time, so a deploy never takes the API away.

## What scaling out means
<!-- bite: ce2a6b8f-68d6-4088-ad2c-68e1dc9266ed -->

Load Testing 2 found Mama Put's ceiling: about 200 requests a second per API copy, and the server has four cores sitting mostly idle. And if that one copy crashes at 12:30, every customer in Lagos sees an error at once. Why run one copy when you could run three, and what does it take for three to act as one? **Scaling out only works if any copy can answer any request, so each copy must keep nothing that the others need.**

Node runs your JavaScript on one thread, so one copy uses about one core for its own work. Three copies on a four-core server use three, and leave one for Postgres and the rest. Three copies also mean one can crash, or be replaced in a deploy, while two keep serving.

## Where we stopped
<!-- bite: 0bfe26d5-8b3c-44ba-a8ae-02d8e2459a5c -->

Customers reach Caddy, Caddy reaches the gateway, and the gateway sends API traffic to `api:3000`: one name, one container. Here's what changes in this lesson:

![Three API copies in Compose: the gateway looks up the name api every 5 s and gets three addresses, checks /health/ready on each every 2 s, and sends each request to the healthy copy with the fewest requests in flight; workers, notifications and the databases are shared](../../../images/ex-scale-copies.svg)

Part 2 then goes through Mama Put for everything that quietly assumed one copy.

## Think of it like this
<!-- bite: 8c9d01b9-b4d8-428b-8e47-1477d69b1953 -->

A busy buka with one server at the counter has a queue out the door. Mama hires two more. Now the person at the door matters: if she sends customers in strict turns, the one who gets stuck with the customer arguing about change still gets every third customer. A good door person looks at the counters and sends you to whoever is free.

**Where the picture stops working.** The door person can see the counters. The gateway can't see inside a copy; it can only count how many of its own requests each copy hasn't answered yet, and ask each copy "are you ready?" every two seconds.

## Terms used in this lesson
<!-- bite: b8686a52-9787-4ec7-9dc8-d08bc435a066 -->

1. **Copy (or replica)**: This is one running instance of the same service, from the same image, with the same settings. Customers can't tell which copy answered them.
2. **Load balancer**: This is the thing that chooses a copy for each request. In Mama Put, the gateway does it for the API.
3. **Service discovery**: This is how the load balancer learns which copies exist right now, as copies are added, replaced or die.
4. **In flight**: This is a request a copy has been sent but hasn't finished answering. A copy with many in flight is busy or sick.
5. **Rolling deploy**: This is replacing copies one at a time, waiting for each new one to be ready before touching the next.

## Step 1: three copies under one name
<!-- bite: cd42cf41-d782-48d0-8e9b-86f7b07b3208 -->

In `compose.yaml`, the `api` service becomes a shared block and three services that use it. Each joins the network with the **alias** `api`, so the name `api` now finds all three:

```yaml
x-api: &api
  <<: *app
  build: { context: ., dockerfile: api/Dockerfile }
  environment:
    DATABASE_URL: postgres://mama_put_app:${APP_DB_PASSWORD}@postgres:5432/mama_put
    QUEUE_REDIS_URL: redis://queue-redis:6379
    CACHE_REDIS_URL: redis://cache-redis:6379
    OTEL_SERVICE_NAME: api
    OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318
  networks: { default: { aliases: [api] } }
  volumes: [photos:/app/api/uploads/photos]
  depends_on:
    migrate: { condition: service_completed_successfully }
    queue-redis: { condition: service_healthy }
  healthcheck:
    test: ["CMD", "node", "-e", "fetch('http://127.0.0.1:3000/health/ready').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"]
    interval: 10s
    start_period: 20s

services:
  api-1: { <<: *api }
  api-2: { <<: *api }
  api-3: { <<: *api }
```

Why three named services and not `deploy: replicas: 3`? Because step 6 replaces them **one at a time**, and Compose can only do that to services it can name. The alias gives them one name for everyone else.

Ask Docker's own DNS server what `api` means now:

```bash
docker compose exec gateway node -e "require('node:dns').promises.resolve4('api').then(console.log)"
# [ '172.18.0.7', '172.18.0.8', '172.18.0.9' ]
```

Three addresses, in a different order each time you ask. The gateway's `depends_on` changes from `api` to all three.

## Step 2: why "just use the name" isn't enough
<!-- bite: e1c6038e-9852-4566-acba-8e39c7b6a8da -->

The gateway already sends to `http://api:3000`. Doesn't Docker's DNS share the load by itself? Badly. The gateway keeps connections open and reuses them (keep-alive, which is good for speed), so the name is only looked up when a **new** connection opens. Most requests ride on connections already made, to whichever copy the first lookups happened to return. And DNS knows nothing about health: a copy that's shutting down, or stuck, keeps getting its share.

So the gateway does three jobs itself: **find** the copies, **check** them, and **choose** one for each request.

## Step 3: finding and checking the copies
<!-- bite: d3b9884b-0524-47a8-85c3-8cd1f1c3ad2c -->

`gateway/src/upstreams.ts`:

```ts
import { resolve4 } from "node:dns/promises";

export type Copy = { url: string; inFlight: number; healthy: boolean };

export class Upstreams {
  private copies = new Map<string, Copy>();
  constructor(private host: string, private port: number) {}

  async refresh(): Promise<void> {                      // every 5 s: which copies exist?
    const ips = await resolve4(this.host).catch(() => null);
    if (!ips) return;                                   // a DNS hiccup: keep the list we had
    for (const ip of ips) {
      if (!this.copies.has(ip)) this.copies.set(ip, { url: `http://${ip}:${this.port}`, inFlight: 0, healthy: false });
    }
    for (const ip of this.copies.keys()) if (!ips.includes(ip)) this.copies.delete(ip);
  }

  async check(): Promise<void> {                        // every 2 s: which copies are ready?
    await Promise.all([...this.copies.values()].map(async (c) => {
      c.healthy = await fetch(`${c.url}/health/ready`, { signal: AbortSignal.timeout(1_000) })
        .then((r) => r.ok, () => false);
    }));
  }

  markDown(copy: Copy): void { copy.healthy = false; }  // after a refused connection; the next check decides again

  pick(): Copy | undefined {                            // the healthy copy with the fewest requests in flight
    let best: Copy | undefined;
    for (const c of this.copies.values()) {
      if (c.healthy && (!best || c.inFlight < best.inFlight)) best = c;
    }
    return best;
  }
}
```

Three details matter:

1. **A new copy starts unhealthy.** It gets no requests until its first readiness check passes, so a copy still connecting to Postgres is never sent a customer.
2. **A failed lookup changes nothing.** Forgetting every copy because DNS hiccuped once would turn a small problem into an outage.
3. **Readiness, not liveness.** `/health/ready` is Production Config and Docker 1's "send me traffic" check. It's what turns to `503` when a copy starts shutting down, and that's what step 6 relies on.

## Step 4: choosing a copy for each request
<!-- bite: 84366af1-9fa4-461c-9ef7-5245a46b3fb8 -->

In `gateway/src/app.ts`, a small middleware picks the copy and counts the request in flight until its answer has gone; the proxy from API Gateway sends it there with `router`:

```ts
const apiCopies = new Upstreams("api", 3000);
await apiCopies.refresh();
await apiCopies.check();
setInterval(() => void apiCopies.refresh(), 5_000).unref();
setInterval(() => void apiCopies.check(), 2_000).unref();

type Routed = Request & { copy?: Copy };

function chooseApiCopy(req: Routed, res: Response, next: NextFunction) {
  const copy = apiCopies.pick();
  if (!copy) return sendProblem(res, 503, "unavailable", "Try again shortly", "No API copy is ready.");
  copy.inFlight++;
  res.on("close", () => copy.inFlight--);               // answered, failed or abandoned: no longer in flight
  req.copy = copy;
  next();
}

const toApi = createProxyMiddleware<Routed>({
  router: (req) => req.copy!.url,
  on: {
    error: (err, req, res) => {
      if ((err as NodeJS.ErrnoException).code === "ECONNREFUSED") apiCopies.markDown((req as Routed).copy!);
      sendProblem(res as Response, 502, "bad-gateway", "Try again", "The API didn't answer.");
    },
  },
});

app.use("/", chooseApiCopy, toApi);
```

The gateway doesn't retry a failed request on another copy. A `POST /v2/orders` that reached a copy may have placed the order before the connection broke; resending it is the app's decision, with its idempotency key (Idempotency 1), not the gateway's.

## Seeing one sick copy
<!-- bite: 3619b588-4ead-4e34-b91e-db630894d7ac -->

Why count requests in flight instead of simply taking turns? Picture 1,000 requests over 10 seconds, three copies, and copy 2 sick: its database connection is bad, and every answer takes 2 seconds.

![1,000 requests in 10 s to three copies, copy 2 sick and taking 2 s per answer: round robin sends 333 customers to the sick copy, least in-flight sends 5](../../../images/ex-lb-sick.svg)

Taking turns (**round robin**) gives copy 2 every third request whatever happens, so 333 customers wait 2 seconds. **Least in flight** notices the requests piling up there: a healthy copy answers in 20 ms and has almost nothing in flight, so copy 2 only gets a request when the others are just as busy. Five customers wait. The readiness check would eventually remove copy 2 too, but counting in flight reacts to the very next request.

## Step 5: the kitchen stream and the rider chat
<!-- bite: b0a42d88-9407-4841-b468-f483dec69b43 -->

Long connections (Real-time Updates 1's kitchen stream, the rider chat's WebSocket) are counted in flight for as long as they're open, so they spread across the copies like everything else. Each stays on the copy it was opened on. That's fine because Real-time Updates 2 and WebSockets 2 already pass every event through Redis pub/sub, so whichever copy holds Mama's tablet's stream gets the events made by the other two.

When that copy is replaced in a deploy, its streams end, and the tablet's reconnect (with jitter, from WebSockets 2) opens a new one on another copy. Nothing is lost: the stream resends from the last event id.

## Step 6: replacing copies one at a time
<!-- bite: aff709b7-11ba-430f-8e9a-10e503578bf5 -->

A deploy used to replace the one API container, with a few seconds where nothing was ready. With three, replace them in turn. `ops/roll.sh` takes the services to replace, in order:

```bash
#!/bin/bash
set -euo pipefail
COMPOSE="docker compose -f compose.yaml ${COMPOSE_PROD:+-f compose.prod.yaml}"
for svc in "$@"; do
  $COMPOSE up -d --no-deps "$svc"                          # stops the old copy (SIGTERM), starts the new one
  for i in $(seq 1 30); do
    status="$(docker inspect -f '{{.State.Health.Status}}' "$($COMPOSE ps -q "$svc")")"
    [ "$status" = healthy ] && continue 2
    sleep 2
  done
  echo "$svc not healthy after 60 s; stopping the rollout here"
  exit 1
done
```

Run it as `ops/roll.sh api-1 api-2 api-3`. (`COMPOSE_PROD=1` adds the production file, which CI and Deployment 2 uses.)

If `api-2`'s new version never becomes healthy, the rollout stops there. Two copies still serve: one new, one old. CI and Deployment 3's rules (expand and contract) are what make it safe for old and new to run side by side.

## Seeing a copy drained
<!-- bite: 88a5b3ad-d11a-4a4a-823a-ae50d05acd1f -->

What happens to the requests on a copy while it's being replaced:

![Replacing three copies one at a time: copy 1 gets SIGTERM and answers not ready; the gateway, checking every 2 s, stops sending to it within 2 s, before the copy stops listening at 5 s; the new copy 1 starts and becomes ready; then copy 2, then copy 3; at least two copies serve throughout](../../../images/ex-rolling-drain.svg)

This is why Production Config and Docker 1's shutdown says "not ready" and **waits 5 seconds** before it stops listening. The gateway checks every 2 seconds, so it has stopped sending new requests well before the copy closes its door. Requests already inside finish normally. Nobody notices the deploy.

## The TypeScript in this lesson
<!-- bite: 3b3a7edf-7bd1-4835-9994-e5a019c60c9a -->

1. **`resolve4(host)`**: asks DNS for every IPv4 address of a name, not just the first, which is what discovery needs.
2. **`AbortSignal.timeout(1_000)`**: a signal that cancels the `fetch` after 1 second, so one hung copy can't hold up the whole check.
3. **`.then((r) => r.ok, () => false)`**: `then` with two functions: the first for an answer, the second for a failure. Either way the result is a plain `true` or `false`.
4. **`continue 2`** (Bash): skip to the next round of the **outer** loop, here the next copy.
5. **`createProxyMiddleware<Routed>`**: tells the proxy that `req` has our `copy` field, so `router` can read it with types.

## Your project so far
<!-- bite: e994fc36-19f2-4702-95cd-874f1583e8eb -->

```text
mama-put/
├── compose.yaml                         ← x-api block; api-1, api-2, api-3 with the alias api
├── ops/
│   └── roll.sh                          ← NEW: replaces the named services one at a time
└── gateway/src/
    ├── upstreams.ts                     ← NEW: find (DNS every 5 s), check (every 2 s), pick (fewest in flight)
    └── app.ts                           ← chooseApiCopy before the proxy; router; markDown on a refused connection
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ab2e5306-5436-4603-b937-7e603f137fe2 -->

1. **Trusting DNS to balance.** Kept-alive connections stick to whatever the first lookup returned, and DNS knows nothing about health.
2. **Sending to a new copy before it's ready.** Start every copy as unhealthy; let its first readiness check pass.
3. **Round robin with a sick copy.** It keeps getting its full share. Count requests in flight.
4. **Retrying POSTs in the load balancer.** It may already have worked. Leave retries to the client and its idempotency key.
5. **Stopping a copy without draining.** Say "not ready", wait longer than the balancer's check interval, then close.

## Check your understanding
<!-- bite: e9147334-d868-4744-8ac2-3731c1f87978 -->

Try each one before you open the answer.

1. <!-- q: mcq id="53b890c1" -->
   Three copies have these requests in flight: copy 1 has 4, copy 2 has 1 but is failing its readiness check, copy 3 has 2. Which copy gets the next request?

   - [x] Copy 3
   - [ ] Copy 2
   - [ ] Copy 1
   - [ ] None: one copy is unhealthy, so the gateway answers 503

   <details><summary>Answer</summary>

   Copy 3. `pick()` only looks at healthy copies, so copy 2 is skipped even though it has the fewest. Between copies 1 and 3, copy 3 has fewer in flight.

   </details>

2. <!-- q: exact id="e39f14df" answer="200" -->
   600 requests arrive over 6 seconds and are shared by round robin across three copies. One copy is sick and every answer from it takes 2 seconds. How many customers get a 2-second answer?

   <details><summary>Answer</summary>

   200. Round robin gives each copy every third request whatever happens: 600 ÷ 3 = 200 go to the sick copy. (Least in flight would send it far fewer, because its requests pile up.)

   </details>

3. <!-- q: open id="95c24c3a" -->
   Why isn't it enough for the gateway to send everything to `http://api:3000` now that `api` resolves to three addresses?

   <details><summary>Answer</summary>

   The gateway reuses open connections (keep-alive), so the name is only looked up when a new connection is made; most requests go to whichever copies the first lookups returned. DNS also knows nothing about health, so a copy that's shutting down or stuck keeps getting requests. The gateway has to find the copies, check them and choose one itself.

   </details>

4. <!-- q: mcq id="6e426d6c" -->
   The gateway checks readiness every 2 seconds. During a deploy, an API copy gets SIGTERM, answers "not ready", and stops listening 5 seconds later. What happens to a request the gateway sends it at second 1?

   - [x] The copy still answers it normally
   - [ ] It fails, because the copy is shutting down
   - [ ] The gateway retries it on another copy
   - [ ] It waits until the new copy is ready

   <details><summary>Answer</summary>

   The copy answers it. It keeps listening for 5 seconds after saying "not ready", exactly so that requests sent before the gateway noticed still succeed. By second 2 the gateway has stopped sending it new ones.

   </details>

5. <!-- q: open id="626bf64f" -->
   The second copy's new version never becomes healthy and `roll.sh` stops. How many copies serve customers now, of which versions, and why is that safe?

   <details><summary>Answer</summary>

   Two: copy 1 on the new version and copy 3 on the old one (copy 2's new version isn't ready, so it gets nothing). That's safe because migrations follow expand and contract (CI and Deployment 3): every schema change works for both the old and the new code, so the two versions can serve side by side while you fix or roll back.

   </details>

## Practice
<!-- bite: 0165322e-fca4-478e-b96e-661aa3beda6e -->

1. Turn `api` into `api-1`, `api-2` and `api-3` with the alias, and check with `resolve4` that the name returns three addresses.
2. Write `Upstreams` and `chooseApiCopy`, and log which copy answered each request (the API's request log already has its host name).
3. Make one copy sick: put Toxiproxy (from SLOs and Chaos 2) between `api-2` and Postgres with 2 s of latency. Send load and count how many requests each copy got.
4. Write `roll.sh` and run it while k6's smoke test from Load Testing 1 is running.

**Done when** `docker compose ps` shows three healthy API copies; stopping one with `docker compose stop api-2` during a k6 run causes no failed requests; the sick-copy test sends the slow copy only a small share of requests; and a full `ops/roll.sh api-1 api-2 api-3` during the smoke test finishes with zero errors in k6's report.

## Before moving on
<!-- bite: 98e98dda-c273-4c44-9ad8-75569be72256 -->

Three copies act as one: the gateway finds them, checks them, sends each request to the least busy, and a deploy replaces them without anyone noticing.

But three copies can disagree in ways one copy never could. Prometheus still scrapes `api:9464`. Every copy has its own pool of database connections. Photos live on a disk. What else in Mama Put quietly assumed there was only one?

**Next:** [[backend/frameworks/express/08-production/089-scaling-out-2|Scaling Out 2: Everything That Assumed One Copy]]. Going through Mama Put, piece by piece, for state that breaks with three.

## Related
<!-- bite: 189880a8-a7f8-46a2-8c70-836a7d7ac2d2 -->

- [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]] in the core: one process's limit, then three
- [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]] in the core: round robin and least connections
- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] in the core: health checks and draining
- [[backend/11-system-design/05-service-discovery/index|Service Discovery]] in the core: servers that come and go
- [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Previous: Production Config and Docker 3]]

## About this lesson
<!-- bite: df10276a-f0ac-4a96-9195-6d43ce8ff625 -->

**Level:** Advanced. Lesson 88, part 1 of 2 on scaling out, in [[backend/frameworks/express/index|Express]]. Covers why one Node copy uses one core, three named API services sharing the network alias `api`, why DNS alone balances badly (keep-alive, no health), an `Upstreams` class in the gateway (DNS discovery every 5 s, readiness checks every 2 s, new copies unhealthy until checked), least-in-flight choice and why it beats round robin with a sick copy (333 vs 5 slow answers in the asserted example), no retries of POSTs in the balancer, long streams across copies, `roll.sh` for one-at-a-time deploys, and draining with Production Config and Docker 1's 5-second wait. Added on 2026-12-10 as one of the missing Mama Put steps. Not run yet (see the subject's live-run list).
