---
id: 6f0319c3-7917-4574-bdb9-ff89714dc649
---

# Scaling Out 1: Three Copies Behind the Gateway

**Scaling out means running more copies of the same service and sharing the requests between them, instead of buying a bigger machine for one copy (scaling up).**

## Before you start
<!-- bite: feafb0d7-6f6c-4698-817c-481a79a1a623 -->

You should have the whole system in Compose from [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]], readiness and the polite shutdown from [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]], the gateway from [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]], and the breakpoint from [[backend/frameworks/net-http/08-production/081-load-testing-2|Load Testing 2]].

The ideas are taught in the core's [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]], [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]], [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] and [[backend/11-system-design/05-service-discovery/index|Service Discovery]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run three copies of the API in Compose under one name.
2. Make the gateway find the copies, check their health, and send each request to the least busy one.
3. Explain why "least in flight" beats "take turns" when one copy is sick.
4. Replace the copies one at a time, so a deploy never takes the API away.

## What scaling out means
<!-- bite: 9ec00766-03cb-461b-9905-2769552b35d9 -->

Load Testing 2 found where one copy saturates, with the server's cores shared by Postgres and the rest. And if that one copy crashes at 12:30, every customer in Lagos sees an error at once. Why run one copy when you could run three, and what does it take for three to act as one? **Scaling out only works if any copy can answer any request, so each copy must keep nothing that the others need.**

A Go copy's goroutines share every core, so three copies do not triple the CPU work the way three single-threaded processes would. What they buy is different: one copy can crash, hang on a slow dependency, or be replaced in a deploy while two keep serving, and slow requests pile up in one copy without blocking the others' answers.

## Where we stopped
<!-- bite: 339f08ef-c7d1-4924-89b5-df8fbea087b4 -->

Customers reach Caddy, Caddy reaches the gateway, and the gateway sends API traffic to `api:8080`. Production Config and Docker 3 already runs the API as two unnamed replicas behind that name, but the gateway still just uses the name. Here's what changes in this lesson:

![Three API copies in Compose: the gateway looks up the name api every 5 s and gets three addresses, checks /readyz on each every 2 s, and sends each request to the healthy copy with the fewest requests in flight; workers, notifications and the databases are shared](../../../images/nh-scale-copies.svg)

Part 2 then goes through Mama Put for everything that quietly assumed one copy.

## Think of it like this
<!-- bite: fab63cba-3bfb-4549-a921-439db500a8b6 -->

A busy buka with one server at the counter has a queue out the door. Mama hires two more. Now the person at the door matters: if she sends customers in strict turns, the one who gets stuck with the customer arguing about change still gets every third customer. A good door person looks at the counters and sends you to whoever is free.

**Where the picture stops working.** The door person can see the counters. The gateway can't see inside a copy; it can only count how many of its own requests each copy hasn't answered yet, and ask each copy "are you ready?" every two seconds.

## Terms used in this lesson
<!-- bite: 26f81672-b35b-4a48-bef1-41c03a5037a2 -->

1. **Copy (or replica)**: This is one running instance of the same service, from the same image, with the same settings. Customers can't tell which copy answered them.
2. **Load balancer**: This is the thing that chooses a copy for each request. In Mama Put, the gateway does it for the API.
3. **Service discovery**: This is how the load balancer learns which copies exist right now, as copies are added, replaced or die.
4. **In flight**: This is a request a copy has been sent but hasn't finished answering. A copy with many in flight is busy or sick.
5. **Rolling deploy**: This is replacing copies one at a time, waiting for each new one to be ready before touching the next.

## Step 1: three copies under one name
<!-- bite: 630cf558-0dad-493a-a6a1-1c73194207fe -->

In `compose.yaml`, the `api` service becomes a shared block and three services that use it. Each joins the network with the **alias** `api`, so the name `api` now finds all three:

```yaml
x-api: &api
  <<: *go-service
  image: ${IMAGE_PREFIX:-mamaput}-api:${VERSION:-dev}
  build: { context: ., args: { CMD: api, VERSION: "${VERSION:-dev}" } }
  env_file: [deploy/api.env]
  environment:
    DATABASE_URL_FILE: /run/secrets/api_database_url
    JWT_SECRET_FILE: /run/secrets/jwt_secret
    PAYSTACK_SECRET_KEY_FILE: /run/secrets/paystack_secret_key
  secrets: [api_database_url, jwt_secret, paystack_secret_key]
  networks:
    backend: {}
    edge: { aliases: [api] }        # the alias: the name api finds every copy
  depends_on:
    migrate: { condition: service_completed_successfully }
    redis-queue: { condition: service_healthy }
    redis-cache: { condition: service_started }
    nats: { condition: service_healthy }

services:
  api-1: { <<: *api }
  api-2: { <<: *api }
  api-3: { <<: *api }
```

Why three named services and not `deploy: replicas: 3`? Because step 6 replaces them **one at a time**, and Compose can only do that to services it can name. The alias gives them one name for everyone else.

Ask Docker's own DNS server what `api` means now:

```bash
docker run --rm --network mama-put_backend alpine:3.20 nslookup api
# Address: 172.18.0.7, 172.18.0.8, 172.18.0.9 — three answers, in a different order each time
```

Three addresses, in a different order each time you ask. The gateway's `depends_on` changes from `api` to all three.

## Step 2: why "just use the name" isn't enough
<!-- bite: 6819a08b-c1cc-481d-809b-357f8eaa47c4 -->

The gateway already sends to `http://api:8080`. Doesn't Docker's DNS share the load by itself? Badly. The gateway keeps connections open and reuses them (keep-alive, which is good for speed), so the name is only looked up when a **new** connection opens. Most requests ride on connections already made, to whichever copy the first lookups happened to return. And DNS knows nothing about health: a copy that's shutting down, or stuck, keeps getting its share.

So the gateway does three jobs itself: **find** the copies, **check** them, and **choose** one for each request.

## Step 3: finding and checking the copies
<!-- bite: 7d04751a-9bc6-466e-908d-de9adbcc623b -->

`internal/gateway/upstreams.go`. The gateway already has a proxy for the API; this is the list of copies it chooses from:

```go
package gateway

import (
	"context"
	"fmt"
	"net"
	"net/http"
	"sync"
	"sync/atomic"
	"time"
)

// Copy is one running API copy. inFlight is counted with atomics;
// healthy is guarded by Upstreams.mu.
type Copy struct {
	addr     string // the copy's IP, as found by DNS
	url      string // http://<addr>:8080, where the API serves traffic
	inFlight int64
	healthy  bool
}

type Upstreams struct {
	host      string // "api"
	port      int    // 8080: traffic
	adminPort int    // 9100: /readyz on each copy's admin port

	mu     sync.Mutex
	copies map[string]*Copy
	client *http.Client
}

func NewUpstreams(host string, port, adminPort int) *Upstreams {
	return &Upstreams{host: host, port: port, adminPort: adminPort,
		copies: map[string]*Copy{}, client: &http.Client{Timeout: time.Second}}
}

// Refresh asks DNS which copies exist now. A failed lookup changes
// nothing: forgetting every copy over one hiccup would cause an outage.
func (u *Upstreams) Refresh(ctx context.Context) {
	ips, err := net.DefaultResolver.LookupIP(ctx, "ip4", u.host)
	if err != nil {
		return
	}
	seen := map[string]bool{}
	for _, ip := range ips {
		s := ip.String()
		seen[s] = true
		if _, ok := u.copies[s]; !ok {
			u.copies[s] = &Copy{addr: s, url: fmt.Sprintf("http://%s:%d", s, u.port)}
		}
	}
	for s := range u.copies {
		if !seen[s] {
			delete(u.copies, s)
		}
	}
}

// Check asks every copy whether it is ready. A new copy starts
// unhealthy and gets no requests until its first check passes.
func (u *Upstreams) Check(ctx context.Context) {
	u.mu.Lock()
	copies := make([]*Copy, 0, len(u.copies))
	for _, c := range u.copies {
		copies = append(copies, c)
	}
	u.mu.Unlock()
	for _, c := range copies {
		ready := u.ready(ctx, c)
		u.mu.Lock()
		c.healthy = ready
		u.mu.Unlock()
	}
}

func (u *Upstreams) ready(ctx context.Context, c *Copy) bool {
	ctx, cancel := context.WithTimeout(ctx, time.Second)
	defer cancel()
	url := fmt.Sprintf("http://%s:%d/readyz", c.addr, u.adminPort)
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return false
	}
	resp, err := u.client.Do(req)
	if err != nil {
		return false
	}
	defer resp.Body.Close()
	return resp.StatusCode == http.StatusOK
}

func (u *Upstreams) MarkDown(c *Copy) {
	u.mu.Lock()
	c.healthy = false
	u.mu.Unlock()
}

// Pick returns the healthy copy with the fewest requests in flight.
func (u *Upstreams) Pick() *Copy {
	u.mu.Lock()
	defer u.mu.Unlock()
	var best *Copy
	for _, c := range u.copies {
		if !c.healthy {
			continue
		}
		if best == nil || atomic.LoadInt64(&c.inFlight) < atomic.LoadInt64(&best.inFlight) {
			best = c
		}
	}
	return best
}

// Run refreshes now, then every 5 s finds the copies and every 2 s checks them.
func (u *Upstreams) Run(ctx context.Context) {
	u.Refresh(ctx)
	u.Check(ctx)
	go func() {
		t := time.NewTicker(5 * time.Second)
		defer t.Stop()
		for {
			select {
			case <-ctx.Done():
				return
			case <-t.C:
				u.Refresh(ctx)
			}
		}
	}()
	go func() {
		t := time.NewTicker(2 * time.Second)
		defer t.Stop()
		for {
			select {
			case <-ctx.Done():
				return
			case <-t.C:
				u.Check(ctx)
			}
		}
	}()
}
```

Three details matter:

1. **A new copy starts unhealthy.** It gets no requests until its first readiness check passes, so a copy still connecting to Postgres is never sent a customer.
2. **A failed lookup changes nothing.** Forgetting every copy because DNS hiccuped once would turn a small problem into an outage.
3. **Readiness, not liveness.** `/readyz` is Production Config and Docker 1's "send me traffic" check. It's what turns to `503` when a copy starts shutting down, and that's what step 6 relies on.

## Step 4: choosing a copy for each request
<!-- bite: b5aa6f12-355a-4211-a16f-6bccce5b1950 -->

In `internal/gateway/gateway.go`, a small middleware around the API proxy picks the copy, counts the request in flight until the proxy returns, and hands the copy to the proxy through the request context:

```go
type copyKey struct{}

func chooseCopy(copies *Upstreams, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		c := copies.Pick()
		if c == nil {
			httpx.WriteError(w, r, apperr.New(apperr.Upstream, "service-unavailable",
				"No API copy is ready. Please try again shortly."))
			return
		}
		atomic.AddInt64(&c.inFlight, 1)
		defer atomic.AddInt64(&c.inFlight, -1) // answered, failed or abandoned: no longer in flight
		ctx := context.WithValue(r.Context(), copyKey{}, c)
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}
```

and the API route's proxy sends the request to the copy it was given. In [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]] the proxy's `Rewrite` set one fixed target; now it reads the picked copy from the inbound request's context, and a refused connection marks that copy down until its next readiness check:

```go
proxy := &httputil.ReverseProxy{
	Rewrite: func(pr *httputil.ProxyRequest) {
		if c, ok := pr.In.Context().Value(copyKey{}).(*Copy); ok {
			u, _ := url.Parse(c.url)
			pr.SetURL(u)
			return
		}
		// ... the fixed target from API Gateway, for the other routes
	},
	ErrorHandler: func(w http.ResponseWriter, r *http.Request, err error) {
		var op *net.OpError
		if errors.As(err, &op) && op.Op == "dial" { // connection refused: the copy is gone
			if c, ok := r.Context().Value(copyKey{}).(*Copy); ok {
				copies.MarkDown(c)
			}
		}
		httpx.WriteError(w, r, apperr.New(apperr.Upstream, "service-unavailable",
			"That service is briefly unavailable. Please try again."))
	},
}
mux.Handle("/", chooseCopy(copies, http.StripPrefix("", proxy))) // the API catch-all, as before
go copies.Run(ctx) // find every 5 s, check every 2 s, until the gateway stops
```

The gateway doesn't retry a failed request on another copy. A `POST /v2/orders` that reached a copy may have placed the order before the connection broke; resending it is the app's decision, with its idempotency key ([[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]), not the gateway's.

## Seeing one sick copy
<!-- bite: 5dd32ffb-a367-4b5f-a948-af8a1fcf0abe -->

Why count requests in flight instead of simply taking turns? Picture 1,000 requests over 10 seconds, three copies, and copy 2 sick: its database connection is bad, and every answer takes 2 seconds.

![1,000 requests in 10 s to three copies, copy 2 sick and taking 2 s per answer: round robin sends 333 customers to the sick copy, least in-flight sends 5](../../../images/nh-lb-sick.svg)

Taking turns (**round robin**) gives copy 2 every third request whatever happens, so 333 customers wait 2 seconds. **Least in flight** notices the requests piling up there: a healthy copy answers in 20 ms and has almost nothing in flight, so copy 2 only gets a request when the others are just as busy. Five customers wait. The readiness check would eventually remove copy 2 too, but counting in flight reacts to the very next request.

## Step 5: the kitchen stream and the rider chat
<!-- bite: 64dd26c7-945e-49f5-887b-3476d95c6dce -->

Long connections ([[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' kitchen stream, the rider chat's WebSocket) are counted in flight for as long as they're open, so they spread across the copies like everything else. Each stays on the copy it was opened on. That's fine because [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]] and [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|WebSockets 2]] already pass every event through Redis pub/sub, so whichever copy holds Mama's tablet's stream gets the events made by the other two.

When that copy is replaced in a deploy, its streams end, and the tablet's reconnect (with jitter, from [[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|WebSockets 2]]) opens a new one on another copy. Nothing is lost: the stream resends from the last event id.

## Step 6: replacing copies one at a time
<!-- bite: 5627bae8-868a-45d9-915b-874b4fb85438 -->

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

Run it as `ops/roll.sh api-1 api-2 api-3`. (`COMPOSE_PROD=1` adds the production file, which [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]] uses; there the same script rolls `gateway-1` and `gateway-2` first.)

If `api-2`'s new version never becomes healthy, the rollout stops there. Two copies still serve: one new, one old. CI and Deployment 3's rules (expand and contract) are what make it safe for old and new to run side by side.

## Seeing a copy drained
<!-- bite: f446646d-c47c-47d0-b3be-38aa74a51d01 -->

What happens to the requests on a copy while it's being replaced:

![Replacing three copies one at a time: copy 1 gets SIGTERM and answers not ready; the gateway, checking every 2 s, stops sending to it within 2 s, before the copy stops listening at 5 s; the new copy 1 starts and becomes ready; then copy 2, then copy 3; at least two copies serve throughout](../../../images/nh-rolling-drain.svg)

This is why Production Config and Docker 1's shutdown says "not ready" and **waits 5 seconds** before it stops listening. The gateway checks every 2 seconds, so it has stopped sending new requests well before the copy closes its door. Requests already inside finish normally. Nobody notices the deploy.

## The Go in this lesson
<!-- bite: 0732fab1-c078-46b8-9515-852b91399dfb -->

1. **`net.DefaultResolver.LookupIP(ctx, "ip4", host)`**: every IPv4 address of a name, not just the first, which is what discovery needs. A failed lookup returns an error and the copy list is left alone.
2. **`atomic.AddInt64(&c.inFlight, 1)`** (or `atomic.Int64`): counts readers and writers from many goroutines at once can share. `defer` takes it back off when the proxy returns.
3. **`context.WithValue`** and **`pr.In.Context()`**: the middleware picks the copy and puts it in the request's context; the proxy's `Rewrite` reads it back from the inbound request.
4. **`errors.As(err, &op)`** with `*net.OpError`: finds the refused dial inside the proxy's error, so that copy can be marked down.
5. **`time.NewTicker`** with `ctx.Done()`: the 5-second and 2-second loops, both stopping when the gateway's context is cancelled.
6. **`continue 2`** (Bash): skip to the next round of the **outer** loop, here the next copy.

## Your project so far
<!-- bite: 02ab76fd-8ce7-4a7c-a3cf-7a5c7467296c -->

```text
mama-put/
├── compose.yaml                         ← x-api block; api-1, api-2, api-3 with the alias api
├── ops/
│   └── roll.sh                          ← NEW: replaces the named services one at a time
└── internal/gateway/
    ├── upstreams.go                     ← NEW: find (DNS every 5 s), check (/readyz every 2 s), pick (fewest in flight)
    └── gateway.go                       ← chooseCopy around the API proxy; MarkDown on a refused dial
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: eec64c96-b6b8-4e1e-854c-e9d64a8583d8 -->

1. **Trusting DNS to balance.** Kept-alive connections stick to whatever the first lookup returned, and DNS knows nothing about health.
2. **Sending to a new copy before it's ready.** Start every copy as unhealthy; let its first readiness check pass.
3. **Round robin with a sick copy.** It keeps getting its full share. Count requests in flight.
4. **Retrying POSTs in the load balancer.** It may already have worked. Leave retries to the client and its idempotency key.
5. **Stopping a copy without draining.** Say "not ready", wait longer than the balancer's check interval, then close.

## Check your understanding
<!-- bite: be333023-6734-447d-865d-99b070ff82a0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0cf9fe76" -->
   Three copies have these requests in flight: copy 1 has 4, copy 2 has 1 but is failing its readiness check, copy 3 has 2. Which copy gets the next request?

   - [x] Copy 3
   - [ ] Copy 2
   - [ ] Copy 1
   - [ ] None: one copy is unhealthy, so the gateway answers 503

   <details><summary>Answer</summary>

   Copy 3. `pick()` only looks at healthy copies, so copy 2 is skipped even though it has the fewest. Between copies 1 and 3, copy 3 has fewer in flight.

   </details>

2. <!-- q: exact id="b8616398" answer="200" -->
   600 requests arrive over 6 seconds and are shared by round robin across three copies. One copy is sick and every answer from it takes 2 seconds. How many customers get a 2-second answer?

   <details><summary>Answer</summary>

   200. Round robin gives each copy every third request whatever happens: 600 ÷ 3 = 200 go to the sick copy. (Least in flight would send it far fewer, because its requests pile up.)

   </details>

3. <!-- q: open id="06d2fd8b" -->
   Why isn't it enough for the gateway to send everything to `http://api:8080` now that `api` resolves to three addresses?

   <details><summary>Answer</summary>

   The gateway reuses open connections (keep-alive), so the name is only looked up when a new connection is made; most requests go to whichever copies the first lookups returned. DNS also knows nothing about health, so a copy that's shutting down or stuck keeps getting requests. The gateway has to find the copies, check them and choose one itself.

   </details>

4. <!-- q: mcq id="240f245f" -->
   The gateway checks readiness every 2 seconds. During a deploy, an API copy gets SIGTERM, answers "not ready", and stops listening 5 seconds later. What happens to a request the gateway sends it at second 1?

   - [x] The copy still answers it normally
   - [ ] It fails, because the copy is shutting down
   - [ ] The gateway retries it on another copy
   - [ ] It waits until the new copy is ready

   <details><summary>Answer</summary>

   The copy answers it. It keeps listening for 5 seconds after saying "not ready", exactly so that requests sent before the gateway noticed still succeed. By second 2 the gateway has stopped sending it new ones.

   </details>

5. <!-- q: open id="4d964300" -->
   The second copy's new version never becomes healthy and `roll.sh` stops. How many copies serve customers now, of which versions, and why is that safe?

   <details><summary>Answer</summary>

   Two: copy 1 on the new version and copy 3 on the old one (copy 2's new version isn't ready, so it gets nothing). That's safe because migrations follow expand and contract (CI and Deployment 3): every schema change works for both the old and the new code, so the two versions can serve side by side while you fix or roll back.

   </details>

## Practice
<!-- bite: 5ecb845e-4f6d-4bdc-bac2-fbedda464ab5 -->

1. Turn `api` into `api-1`, `api-2` and `api-3` with the alias, and check with `nslookup api` on the backend network that the name returns three addresses.
2. Write `Upstreams` and `chooseApiCopy`, and log which copy answered each request (the API's request log already has its host name).
3. Make one copy sick: put Toxiproxy (from [[backend/frameworks/net-http/08-production/083-slos-and-chaos-2|SLOs and Chaos 2]]) between `api-2` and Postgres with 2 s of latency. Send load and count how many requests each copy got.
4. Write `roll.sh` and run it while k6's smoke test from Load Testing 1 is running.

**Done when** `docker compose ps` shows three healthy API copies; stopping one with `docker compose stop api-2` during a k6 run causes no failed requests; the sick-copy test sends the slow copy only a small share of requests; and a full `ops/roll.sh api-1 api-2 api-3` during the smoke test finishes with zero errors in k6's report.

## Before moving on
<!-- bite: c1feaad6-023b-48be-b7d7-23d88840ca90 -->

Three copies act as one: the gateway finds them, checks them, sends each request to the least busy, and a deploy replaces them without anyone noticing.

But three copies can disagree in ways one copy never could. Prometheus still scrapes `api:9100`. Every copy has its own pool of database connections. Photos live on a disk. What else in Mama Put quietly assumed there was only one?

**Next:** [[backend/frameworks/net-http/08-production/090-scaling-out-2|Scaling Out 2: Everything That Assumed One Copy]]. Going through Mama Put, piece by piece, for state that breaks with three.

## Related
<!-- bite: 2aff63ad-eaed-4531-bd22-b02214525140 -->

- [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]] in the core: one process's limit, then three
- [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]] in the core: round robin and least connections
- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] in the core: health checks and draining
- [[backend/11-system-design/05-service-discovery/index|Service Discovery]] in the core: servers that come and go
- [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Previous: Production Config and Docker 3]]

## About this lesson
<!-- bite: 253a151e-6c6a-4369-a1db-64111ae69793 -->

- **Not run yet:** written on 2026-12-12 from [[backend/frameworks/express/08-production/088-scaling-out-1|Scaling Out 1 in Express]] in Go; not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 89, part 1 of 2 on scaling out, in [[backend/frameworks/net-http/index|net/http]]. Covers what copies buy a Go service, three named API services sharing the network alias `api`, why DNS alone balances badly (keep-alive, no health), an `Upstreams` type in the gateway (DNS discovery every 5 s, readiness checks against each copy's admin port every 2 s, new copies unhealthy until checked), least-in-flight choice and why it beats round robin with a sick copy (333 vs 5 slow answers in the asserted example), no retries of POSTs in the balancer, long streams across copies, `roll.sh` for one-at-a-time deploys, and draining with Production Config and Docker 1's 5-second wait.
- **History:** the gateway program is [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]]'s; this lesson gives its API proxy a choice of copies.
