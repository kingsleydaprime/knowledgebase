---
id: f6b23c86-58f8-4979-b842-fc145a60e0b5
---

# Scaling Out 1: Three Copies Behind the Gateway

**Scaling out means running more copies of the same service and sharing the requests between them, instead of buying a bigger machine for one copy (scaling up).**

## Before you start
<!-- bite: 5a166826-6416-41b5-8690-61ba07c337c2 -->

You should have the whole system in Compose from [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Production Config and Docker 3]], readiness and the polite shutdown from [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]], the gateway from [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]], and the breakpoint from [[backend/frameworks/axum/08-production/087-load-testing-2|Load Testing 2]].

The ideas are taught in the core's [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]], [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]], [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] and [[backend/11-system-design/05-service-discovery/index|Service Discovery]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run three copies of the API in Compose under one name.
2. Make the gateway find the copies, check their health, and send each request to the least busy one.
3. Explain why "least in flight" beats "take turns" when one copy is sick.
4. Replace the copies one at a time, so a deploy never takes the API away.

## What scaling out means
<!-- bite: 86d02747-47eb-47a7-940b-e9346379ebd7 -->

Load Testing 2 found Mama Put's ceiling: about 200 requests a second per API copy, and the server has cores sitting mostly idle. And if that one copy crashes at 12:30, every customer in Lagos sees an error at once. Why run one copy when you could run three, and what does it take for three to act as one? **Scaling out only works if any copy can answer any request, so each copy must keep nothing that the others need.**

One Axum copy on Tokio uses the machine's cores for its worker threads, but a single copy's ceiling (Load Testing 2's 200 a second, set by its pools and its hashing) arrives well before a 4-core server is full. Three copies use three times the room, and leave headroom for Postgres and the rest. Three copies also mean one can crash, or be replaced in a deploy, while two keep serving.

## Where we stopped
<!-- bite: e3255388-c7dd-4146-83cb-075295e38950 -->

Customers reach Caddy, Caddy reaches the gateway, and the gateway sends API traffic to `api:8080`: one name, one container. Here's what changes in this lesson:

![Three API copies in Compose: the gateway resolves the name api every 5 s and gets three addresses, checks /readyz on each copy every 2 s, and sends each request to the healthy copy with the fewest requests in flight; workers, notifications and the databases are shared](../../../images/ax-scale-copies.svg)

[[backend/frameworks/axum/08-production/096-scaling-out-2|Part 2]] then goes through Mama Put for everything that quietly assumed one copy.

## Think of it like this
<!-- bite: 60bc8d64-adce-4f3d-88b4-2b525da5e332 -->

A busy buka with one server at the counter has a queue out the door. Mama hires two more. Now the person at the door matters: if she sends customers in strict turns, the one who gets stuck with the customer arguing about change still gets every third customer. A good door person looks at the counters and sends you to whoever is free.

**Where the picture stops working.** The door person can see the counters. The gateway can't see inside a copy; it can only count how many of its own requests each copy hasn't answered yet, and ask each copy "are you ready?" every two seconds.

## Terms used in this lesson
<!-- bite: 9ea00f0c-6fd0-48ef-89ee-6ba231a166c9 -->

1. **Copy (or replica)**: This is one running instance of the same service, from the same image, with the same settings. Customers can't tell which copy answered them.
2. **Load balancer**: This is the thing that chooses a copy for each request. In Mama Put, the gateway does it for the API.
3. **Service discovery**: This is how the load balancer learns which copies exist right now, as copies are added, replaced or die.
4. **In flight**: This is a request a copy has been sent but hasn't finished answering. A copy with many in flight is busy or sick.
5. **Rolling deploy**: This is replacing copies one at a time, waiting for each new one to be ready before touching the next.

## Step 1: three copies under one name
<!-- bite: cb6b1dd8-c2c9-4903-a640-fcc80196c799 -->

In `compose.yaml`, the `api` service becomes a shared block and three services that use it. Each joins the backend network with the **alias** `api`, so the name `api` now finds all three:

```yaml
x-api-base: &api-base
  image: ${REGISTRY:-mama-put}/api:${TAG:-dev}
  build: { context: ., target: api }
  # ...every setting the single api service had...
  networks:
    backend: { aliases: [api] }
  volumes: [uploads:/data/uploads]
  depends_on:
    postgres: { condition: service_healthy }
  healthcheck:
    test: ["CMD", "/usr/local/bin/mama-put", "healthcheck"]
    interval: 10s
    start_period: 20s
  stop_grace_period: 20s

services:
  api-1: { <<: *api-base }
  api-2: { <<: *api-base }
  api-3: { <<: *api-base }
  # gateway's depends_on now names api-1, api-2, api-3 (all healthy), not api
```

Why three named services and not `deploy: replicas: 3`? Because step 6 replaces them **one at a time**, and Compose can only do that to services it can name. The alias gives them one name for everyone else.

Ask Docker's own DNS server what `api` means now:

```bash
docker compose exec gateway getent hosts api
# 172.20.0.7    api   (then .8, .9 — a different order each time)
```

Three addresses, in a different order each time you ask.

## Step 2: why "just use the name" isn't enough
<!-- bite: 507fb843-4d30-437a-b7e9-ff59dcc7a8cb -->

The gateway already sends to `http://api:8080`. Doesn't Docker's DNS share the load by itself? Badly. The gateway keeps connections open and reuses them (keep-alive, which is good for speed), so the name is only looked up when a **new** connection opens. Most requests ride on connections already made, to whichever copy the first lookups happened to return. And DNS knows nothing about health: a copy that's shutting down, or stuck, keeps getting its share.

So the gateway does three jobs itself: **find** the copies, **check** them, and **choose** one for each request.

## Step 3: finding and checking the copies
<!-- bite: fb4b4e36-3ab1-4193-abbe-b0752d56e997 -->

`gateway/src/upstreams.rs`:

```rust
//! Which API copies exist, whether they're ready, and how busy each is.
//! Discovery by DNS (every 5 s), readiness by GET /readyz (every 2 s), choice by fewest in flight.

#[derive(Clone)]
pub struct Copy {
    pub ip: IpAddr,
    pub in_flight: Arc<AtomicUsize>,
    pub healthy: Arc<AtomicBool>,
}

#[derive(Clone)]
pub struct Upstreams {
    copies: Arc<Mutex<HashMap<IpAddr, Copy>>>,
    check_client: reqwest::Client,   // 1 s timeout: one hung copy can't hold up the whole check
}

impl Upstreams {
    pub fn new() -> Self { /* ... */ }

    /// Every 5 s: which copies exist? A failed lookup changes nothing.
    pub async fn refresh(&self) {
        let Ok(addrs) = tokio::net::lookup_host(("api", 8080)).await else { return };
        let mut copies = self.copies.lock().unwrap();
        let seen: HashSet<IpAddr> = addrs.map(|a| a.ip()).collect();
        for ip in &seen {
            copies.entry(*ip).or_insert_with(|| Copy {
                ip: *ip, in_flight: Arc::new(AtomicUsize::new(0)), healthy: Arc::new(AtomicBool::new(false)),
            }); // a new copy starts unhealthy: no traffic until its first readiness check passes
        }
        copies.retain(|ip, _| seen.contains(ip));
    }

    /// Every 2 s: which copies are ready? `GET /readyz` on each copy's own address.
    pub async fn check(&self) {
        let copies: Vec<Copy> = self.copies.lock().unwrap().values().cloned().collect();
        for copy in copies {
            let url = format!("http://{}:8080/readyz", copy.ip);
            let ok = self.check_client.get(&url).send().await.map(|r| r.status().is_success()).unwrap_or(false);
            copy.healthy.store(ok, Ordering::SeqCst);
        }
    }

    pub fn mark_down(&self, ip: IpAddr) {
        if let Some(copy) = self.copies.lock().unwrap().get(&ip) {
            copy.healthy.store(false, Ordering::SeqCst);   // the next check decides again
        }
    }

    /// The healthy copy with the fewest requests in flight.
    pub fn pick(&self) -> Option<Copy> {
        self.copies.lock().unwrap().values()
            .filter(|c| c.healthy.load(Ordering::SeqCst))
            .min_by_key(|c| c.in_flight.load(Ordering::SeqCst))
            .cloned()
    }
}
```

Three details matter:

1. **A new copy starts unhealthy.** It gets no requests until its first readiness check passes, so a copy still connecting to Postgres is never sent a customer.
2. **A failed lookup changes nothing.** Forgetting every copy because DNS hiccuped once would turn a small problem into an outage.
3. **Readiness, not liveness.** `/readyz` is Production Config and Docker 1's "send me traffic" check — the one that turns to `503` when a copy starts draining, which is what step 6 relies on.

In `gateway/src/main.rs`, two loops run for the process's life, beside the server:

```rust
let upstreams = Upstreams::new();
tokio::spawn({ let u = upstreams.clone(); async move { loop { u.refresh().await; tokio::time::sleep(Duration::from_secs(5)).await; } } });
tokio::spawn({ let u = upstreams.clone(); async move { loop { u.check().await; tokio::time::sleep(Duration::from_secs(2)).await; } } });
```

## Step 4: choosing a copy for each request
<!-- bite: b687f329-e00a-4737-8ec6-db531994a449 -->

One middleware in the gateway picks the copy **before** the proxy handler runs and puts it on the request as an extension (the typed-extension trick from Calling Other Services Safely 3); the proxy then rewrites the authority to that copy's address — which is why the gateway resolves IPs itself instead of letting hyper look up `api` per connection:

```rust
/// Picks the copy, counts the request in flight until its answer has gone, and
/// hands the choice to the proxy through the request's extensions.
pub async fn choose_copy(
    State(upstreams): State<Upstreams>,
    mut req: Request<Body>, next: Next,
) -> Response {
    let Some(copy) = upstreams.pick() else {
        return problem(503, "unavailable", "No API copy is ready.");
    };
    copy.in_flight.fetch_add(1, Ordering::SeqCst);
    let _guard = InFlight(copy.clone());      // Drop decrements: answered, failed or abandoned
    req.extensions_mut().insert(copy);
    next.run(req).await
}
```

The proxy handler reads the `Copy` extension, sets the upstream URI's authority to `{ip}:8080`, and forwards as before. If hyper's client reports a **refused connection** (the copy died between the readiness check and now), it marks that copy down before answering `502`:

```rust
Err(e) if e.is_connect() => { upstreams.mark_down(copy.ip); problem(502, "bad-gateway", "The API didn't answer.") }
```

The gateway doesn't retry a failed request on another copy. A `POST /v2/orders` that reached a copy may have placed the order before the connection broke; resending it is the app's decision, with its idempotency key ([[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]]), not the gateway's.

## Seeing one sick copy
<!-- bite: ec6fda3f-6cbc-4b07-992a-d75bcdbd5053 -->

Why count requests in flight instead of simply taking turns? Picture 1,000 requests over 10 seconds, three copies, and copy 2 sick: its database connection is bad, and every answer takes 2 seconds.

![1,000 requests in 10 s to three copies, copy 2 sick and taking 2 s per answer: round robin sends 333 customers to the sick copy, least in-flight sends 5](../../../images/ax-lb-sick.svg)

Taking turns (**round robin**) gives copy 2 every third request whatever happens, so 333 customers wait 2 seconds. **Least in flight** notices the requests piling up there: a healthy copy answers in 20 ms and has almost nothing in flight, so copy 2 only gets a request when the others are just as busy. Five customers wait. The readiness check would eventually remove copy 2 too, but counting in flight reacts to the very next request.

## Step 5: the kitchen stream and the rider chat
<!-- bite: 86e24e86-396b-4e4b-ba21-7e0d34f3d129 -->

Long connections ([[backend/frameworks/axum/05-what-real-products-need/053-real-time-1|Real-time Updates 1]]' kitchen stream, the rider chat's WebSocket) are counted in flight for as long as they're open, so they spread across the copies like everything else. Each stays on the copy it was opened on. That's fine because Real-time Updates 2 already carries kitchen news between copies through Postgres `NOTIFY`, and [[backend/frameworks/axum/05-what-real-products-need/056-websockets-2|WebSockets 2]] carries chat through Redis pub/sub, so whichever copy holds Mama's tablet's stream gets the events made by the other two.

When that copy is replaced in a deploy, its streams end, and the tablet's reconnect (with jitter, from WebSockets 2) opens a new one on another copy. Nothing is lost: the stream resends from a fresh snapshot, the chat reconnects with its last sequence number.

## Step 6: replacing copies one at a time
<!-- bite: c700c3b1-3866-47c5-b45d-95dfc0b13984 -->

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

Run it as `ops/roll.sh api-1 api-2 api-3`. (`COMPOSE_PROD=1` adds the production file, which [[backend/frameworks/axum/08-production/101-ci-and-deployment-2|CI and Deployment 2]] uses.)

If `api-2`'s new version never becomes healthy, the rollout stops there. Two copies still serve: one new, one old. CI and Deployment 3's rules (expand and contract) are what make it safe for old and new to run side by side.

## Seeing a copy drained
<!-- bite: 18b1da62-0581-4d82-9202-c4f266b4e37b -->

What happens to the requests on a copy while it's being replaced:

![Replacing three copies one at a time: copy 1 gets SIGTERM and answers not ready; the gateway, checking every 2 s, stops sending to it within 2 s, before the copy stops listening at 5 s; the new copy 1 starts and becomes ready; then copy 2, then copy 3; at least two copies serve throughout](../../../images/ax-rolling-drain.svg)

This is why [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]'s shutdown says "not ready" and **waits 5 seconds** before it stops listening. The gateway checks every 2 seconds, so it has stopped sending new requests well before the copy closes its door. Requests already inside finish normally. Nobody notices the deploy.

## The Rust in this lesson
<!-- bite: 571d6c47-db53-4fcc-811c-c8704ff9088c -->

1. **`tokio::net::lookup_host(("api", 8080))`**: resolves every address of a name, not just the first — the async equivalent of Express's `resolve4`, and the reason discovery returns three copies to choose among.
2. **`Arc<Mutex<HashMap<IpAddr, Copy>>>` with `AtomicUsize`/`AtomicBool` inside `Copy`**: clones of a `Copy` share the same counters, so the choice middleware, the proxy and the checker all see one copy's state. The locks are held for microseconds (pick, insert, remove), never across an `.await` — Async Pitfalls' rule.
3. **A typed extension carrying the choice**, `req.extensions_mut().insert(copy)`: middleware and handler are different functions, and the extension is how the pick travels between them without a new field on any shared state.
4. **A `Drop` guard for the in-flight count**, reused from Load Testing 2's shedder: the count returns however the request ends, including a client hang-up cancelling the future mid-answer.
5. **`continue 2`** (Bash): skip to the next round of the **outer** loop, here the next copy.

## Your project so far
<!-- bite: 009a8df0-945e-44db-953a-74980098cd22 -->

```text
mama-put/
├── compose.yaml                         ← x-api-base block; api-1, api-2, api-3 with the alias api; gateway depends on all three
├── ops/
│   └── roll.sh                          ← NEW: replaces the named services one at a time
└── gateway/src/
    ├── upstreams.rs                     ← NEW: find (lookup_host every 5 s), check (/readyz every 2 s, 1 s timeout), pick (fewest in flight)
    ├── proxy.rs                         ← reads the Copy extension, rewrites the authority, marks a refused copy down
    └── main.rs                          ← the two discovery loops; choose_copy in front of the proxy
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 71b91cc7-f99f-45d9-bf76-c99998799d74 -->

1. **Trusting DNS to balance.** Kept-alive connections stick to whatever the first lookup returned, and DNS knows nothing about health.
2. **Sending to a new copy before it's ready.** Start every copy as unhealthy; let its first readiness check pass.
3. **Round robin with a sick copy.** It keeps getting its full share. Count requests in flight.
4. **Retrying POSTs in the load balancer.** It may already have worked. Leave retries to the client and its idempotency key.
5. **Stopping a copy without draining.** Say "not ready", wait longer than the balancer's check interval, then close.

## Check your understanding
<!-- bite: 6a577bde-7e9e-4800-a80d-bca80bea8a3d -->

Try each one before you open the answer.

1. <!-- q: mcq id="95782fc5" -->
   Three copies have these requests in flight: copy 1 has 4, copy 2 has 1 but is failing its readiness check, copy 3 has 2. Which copy gets the next request?

   - [x] Copy 3
   - [ ] Copy 2
   - [ ] Copy 1
   - [ ] None: one copy is unhealthy, so the gateway answers 503

   <details><summary>Answer</summary>

   Copy 3. `pick()` only looks at healthy copies, so copy 2 is skipped even though it has the fewest. Between copies 1 and 3, copy 3 has fewer in flight.

   </details>

2. <!-- q: exact id="1a6d5693" answer="200" -->
   600 requests arrive over 6 seconds and are shared by round robin across three copies. One copy is sick and every answer from it takes 2 seconds. How many customers get a 2-second answer?

   <details><summary>Answer</summary>

   200. Round robin gives each copy every third request whatever happens: 600 ÷ 3 = 200 go to the sick copy. (Least in flight would send it far fewer, because its requests pile up.)

   </details>

3. <!-- q: open id="eaa50f6f" -->
   Why isn't it enough for the gateway to send everything to `http://api:8080` now that `api` resolves to three addresses?

   <details><summary>Answer</summary>

   The gateway reuses open connections (keep-alive), so the name is only looked up when a new connection is made; most requests go to whichever copies the first lookups returned. DNS also knows nothing about health, so a copy that's shutting down or stuck keeps getting requests. The gateway has to find the copies, check them and choose one itself.

   </details>

4. <!-- q: mcq id="f1ef80d8" -->
   The gateway checks readiness every 2 seconds. During a deploy, an API copy gets SIGTERM, answers "not ready", and stops listening 5 seconds later. What happens to a request the gateway sends it at second 1?

   - [x] The copy still answers it normally
   - [ ] It fails, because the copy is shutting down
   - [ ] The gateway retries it on another copy
   - [ ] It waits until the new copy is ready

   <details><summary>Answer</summary>

   The copy answers it. It keeps listening for 5 seconds after saying "not ready", exactly so that requests sent before the gateway noticed still succeed. By second 2 the gateway has stopped sending it new ones.

   </details>

5. <!-- q: open id="997acee3" -->
   The second copy's new version never becomes healthy and `roll.sh` stops. How many copies serve customers now, of which versions, and why is that safe?

   <details><summary>Answer</summary>

   Two: copy 1 on the new version and copy 3 on the old one (copy 2's new version isn't ready, so it gets nothing). That's safe because migrations follow expand and contract ([[backend/frameworks/axum/08-production/102-ci-and-deployment-3|CI and Deployment 3]]): every schema change works for both the old and the new code, so the two versions can serve side by side while you fix or roll back.

   </details>

## Practice
<!-- bite: b536aaa5-3b2b-4442-9df3-2ce15bf945b5 -->

1. Turn `api` into `api-1`, `api-2` and `api-3` with the alias, and check with `getent hosts api` that the name returns three addresses.
2. Write `upstreams.rs` and `choose_copy`, and log which copy answered each request (the API's request log already carries its trace id; add the copy's IP to the gateway's log line).
3. Make one copy sick: put Toxiproxy (from [[backend/frameworks/axum/08-production/089-slos-and-chaos-2|SLOs and Chaos 2]]) between `api-2` and Postgres with 2 s of latency. Send load and count how many requests each copy got.
4. Write `roll.sh` and run it while k6's smoke test from Load Testing 1 is running.

**Done when** `docker compose ps` shows three healthy API copies; stopping one with `docker compose stop api-2` during a k6 run causes no failed requests; the sick-copy test sends the slow copy only a small share of requests; and a full `ops/roll.sh api-1 api-2 api-3` during the smoke test finishes with zero errors in k6's report.

## Before moving on
<!-- bite: 8a395638-21f2-4336-87f3-e45e998f1e50 -->

Three copies act as one: the gateway finds them, checks them, sends each request to the least busy, and a deploy replaces them without anyone noticing.

But three copies can disagree in ways one copy never could. Prometheus still scrapes `api:9100`. Every copy has its own pool of database connections. Photos live on a shared volume here, but won't on two servers. What else in Mama Put quietly assumed there was only one?

**Next:** [[backend/frameworks/axum/08-production/096-scaling-out-2|Scaling Out 2: Everything That Assumed One Copy]]. Going through Mama Put, piece by piece, for state that breaks with three.

## Related
<!-- bite: 3990fffa-1458-4d5b-a93c-fff7bf866a90 -->

- [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]] in the core: one process's limit, then three
- [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]] in the core: round robin and least connections
- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] in the core: health checks and draining
- [[backend/11-system-design/05-service-discovery/index|Service Discovery]] in the core: servers that come and go
- [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Previous: Production Config and Docker 3]]

## About this lesson
<!-- bite: cdb8f231-5ab2-4deb-a3cc-4a15b363bb41 -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/088-scaling-out-1|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Production Config and Docker 3]] (discovery is `tokio::net::lookup_host` in the gateway crate itself — there is no Express-style proxy `router` hook, so the choice travels as a typed request extension and the proxy rewrites the URI authority; readiness is the API's own `/readyz` on its public port, the health routes Production Config and Docker 1 put there, not a separate admin port; in-flight slots are returned by the same `Drop` guard Load Testing 2's shedder uses), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 95, part 1 of 2 on scaling out, in [[backend/frameworks/axum/index|Axum]]. Covers three named API services sharing the network alias `api`, why DNS alone balances badly (keep-alive, no health), an `Upstreams` discovery loop in the gateway (lookup every 5 s, readiness checks every 2 s, new copies unhealthy until checked), least-in-flight choice and why it beats round robin with a sick copy (333 vs 5 slow answers in the asserted example), no retries of POSTs in the balancer, long streams across copies, `roll.sh` for one-at-a-time deploys, and draining with Production Config and Docker 1's 5-second wait. Written against Axum 0.8 and hyper 1; not run yet.
