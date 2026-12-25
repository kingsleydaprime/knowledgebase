---
id: 5f8f6241-1c00-45ac-9a81-546da8cd2023
---

# Scaling Out 1: Three Copies Behind the Gateway

**Scaling out means running several copies of the same program behind one name, so capacity grows by adding copies rather than by making one copy bigger — and losing one copy degrades service instead of ending it.**

## Before you start
<!-- bite: 6ae72628-b508-4d23-b619-6cbd34d4f912 -->

You should have the gateway from [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]], health endpoints from [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], and the Compose stack from [[backend/frameworks/flask/08-production/087-production-config-and-docker-3|Production Config and Docker 3]].

After this lesson you will be able to:

1. Run three API copies under one `api` alias in Compose.
2. Teach the gateway to *find* (DNS in a thread), *check* (`/readyz`) and *choose* (fewest requests in flight, under a lock) copies itself.
3. Replace copies one at a time with `ops/roll.sh`, draining via readiness before the old copy stops.

## What scaling out means
<!-- bite: 619f04ec-097f-4714-b179-bb4e15ef3133 -->

One API copy handled lunch. Mama is opening two more branches, and load testing found the breakpoint for *one* copy. So how do three copies share one name, stay healthy, and get replaced one at a time? Stateless requests (our whole API, by design since the sessions-are-tokens lessons) can land on any copy. Long-lived ones stay where they opened and reconnect elsewhere when that copy goes.

This is part 1 of 2. Here: three copies, gateway discovery, checking and choosing, and one-at-a-time replacement. Part 2 audits everything that assumed one copy: metrics, connection budgets, photos, gRPC, and per-process state.

## Where we stopped
<!-- bite: 283d4692-725c-4516-9572-ea6093f21d9e -->

One API copy saturates well before three would. The gateway forwards everything to the single `api` container. One copy means one point of saturation *and* one point of failure: replacing it for a deploy means seconds where nothing is ready.

## Think of it like this
<!-- bite: 3c9a9bbf-3ec3-4c92-8649-3a2c8e90470d -->

Mama's single pot serves lunch. For two branches she doesn't buy a pot three times bigger; she hires two more cooks, each with their own pot, taking tickets from one queue. When a cook steps out, the others take the next tickets. When the gas man comes, cooks swap one at a time, so the queue never notices.

**Where the picture stops working.** Cooks can see the queue. Our copies can't see each other — only the ticket-giver (the gateway) sees all three at once. That's why the *gateway* does the counting, and why its counts must be cheap enough to touch on every request.

## Terms used in this lesson
<!-- bite: 6463326f-ae64-4f8b-beb0-126dd495b200 -->

1. **Copy (replica)**: This is one running instance of the same service and image, indistinguishable to clients.
2. **Alias**: This is a second DNS name for several containers at once (`api` → three addresses in Compose).
3. **Least in-flight**: This is choosing, per request, the healthy copy with the fewest requests currently running on it — in this threaded gateway, the fewest gateway threads parked on it.
4. **Drain**: This is removing a copy from rotation (readiness 503) and waiting for it to stop *listening* only after new requests have stopped arriving.

## Step 1: three copies under one name
<!-- bite: 94f746c1-0e16-44dd-9ad7-63dc5698a03e -->

In `compose.yaml`, the `api` service from Production Config and Docker 3 becomes a shared block and three services that use it. Each joins the network with the **alias** `api`, so the name `api` now finds all three:

```yaml
x-api: &api
  <<: *app
  build: { context: ., dockerfile: api/Dockerfile }
  environment:
    DATABASE_URL: postgres://mama_put_app:${APP_DB_PASSWORD}@postgres:5432/mama_put
    QUEUE_REDIS_URL: redis://queue-redis:6379
    CACHE_REDIS_URL: redis://cache-redis:6379
  networks: { default: { aliases: [api] } }
  volumes: [photos:/app/uploads/photos]
  depends_on:
    migrate: { condition: service_completed_successfully }
    queue-redis: { condition: service_healthy }
  healthcheck:
    test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/readyz')\""]
    interval: 10s
    start_period: 20s

services:
  api-1: { <<: *api }
  api-2: { <<: *api }
  api-3: { <<: *api }
```

Why three named services and not `deploy: replicas: 3`? Because Step 6 replaces them **one at a time**, and Compose can only do that to services it can name. The alias gives them one name for everyone else. The gateway's `depends_on` changes from `api` to all three services, waiting for each to be healthy.

Ask DNS what `api` means now (from inside any container on the network):

```bash
docker compose exec gateway python -c "import socket; print(socket.gethostbyname_ex('api')[2])"
# ['172.18.0.7', '172.18.0.8', '172.18.0.9']
```

Three addresses, in a different order each time you ask.

## Step 2: why "just use the name" isn't enough
<!-- bite: 19dfb815-cb8b-4517-bc54-82f619b58f4c -->

The gateway already sends to `http://api:8000`. Doesn't DNS share the load by itself? Badly. The gateway keeps connections open and reuses them (keep-alive, which is good for speed), so the name is only looked up when a **new** connection opens. Most requests ride on connections already made, to whichever copy the first lookups happened to return. And DNS knows nothing about health: a copy that's shutting down, or stuck, keeps getting its share.

So the gateway does three jobs itself: **find** the copies, **check** them, and **choose** one for each request.

## Seeing the three copies
<!-- bite: 2a72e731-ad6b-4461-a4a1-5e77757af796 -->

Three copies under one name, and the three jobs the gateway now does for itself.

![Three API copies behind the gateway: a background thread looks up the name api every 5 seconds and gets three addresses, another checks each copy readiness endpoint every 2 seconds, and each request goes to the healthy copy with the fewest requests in flight, counted under a lock because gateway threads run at the same time.](../../../images/fl11b-copies.svg)

## Step 3: finding and checking — inside the gateway app, with threads
<!-- bite: 1b3307f6-d73c-4c0f-8dde-052fe74dbbf2 -->

`gateway/app/upstreams.py`. Here Flask differs from the sibling subjects aloud: there is no event loop and no lifespan to hold tasks in. Discovery and checking are **daemon threads** started by the factory (the consumer-thread pattern from Splitting Out 3), stopped by an event the factory sets at `atexit`. Discovery is sync `socket.getaddrinfo("api", 8000)` every 5 seconds — blocking *that thread* is fine, because it serves no requests. Checking is a sync `httpx` GET of `/readyz` per copy every 2 seconds, with a 1-second timeout: three sequential probes cost at most three seconds in the worst case, and normally milliseconds.

The counters are the threaded difference: gateway request threads run at the same time, so the pick-and-count must happen under one **`threading.Lock`** — the same lock-guarded dict shape as Security 1's token buckets and Observability 2's metrics registry. A sibling subject whose gateway runs on one event loop mutates its counters between awaits and needs no lock. Ours has no awaits to hide between; the lock is the honest equivalent, held for arithmetic only, never across a network call.

```python
import socket
import threading
import time


class Copy:
    def __init__(self, url: str):
        self.url = url
        self.in_flight = 0
        self.healthy = False          # a new copy starts unhealthy: no traffic until checked


class Upstreams:
    def __init__(self, host: str, port: int, client):
        self._host, self._port, self._client = host, port, client
        self._copies: dict[str, Copy] = {}
        self._lock = threading.Lock()

    def refresh(self) -> None:                      # every 5 s: which copies exist?
        try:
            infos = socket.getaddrinfo(self._host, self._port, proto=socket.IPPROTO_TCP)
        except OSError:
            return                                  # a DNS hiccup: keep the list we had
        ips = {info[4][0] for info in infos}
        with self._lock:
            for ip in ips:
                self._copies.setdefault(ip, Copy(f"http://{ip}:{self._port}"))
            for ip in list(self._copies):
                if ip not in ips:
                    del self._copies[ip]

    def check(self) -> None:                        # every 2 s: which copies are ready?
        with self._lock:
            copies = list(self._copies.values())
        for copy in copies:
            try:
                r = self._client.get(f"{copy.url}/readyz", timeout=1.0)
                copy.healthy = r.status_code == 200
            except Exception:
                copy.healthy = False

    def pick(self) -> Copy | None:                  # healthy copy with fewest in flight
        with self._lock:
            healthy = [c for c in self._copies.values() if c.healthy]
            best = min(healthy, key=lambda c: c.in_flight, default=None)
            if best is not None:
                best.in_flight += 1                 # counted here, under the lock
            return best

    def release(self, copy: Copy) -> None:
        with self._lock:
            copy.in_flight -= 1
```

Three details matter:

1. **A new copy starts unhealthy.** It gets no requests until its first readiness check passes, so a copy still connecting to Postgres is never sent a customer.
2. **A failed lookup changes nothing.** Forgetting every copy because DNS hiccuped once would turn a small problem into an outage.
3. **Readiness, not liveness.** `/readyz` is Production Config and Docker 1's "send me traffic" check — the API's own routes from [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]], through the gateway's sync `httpx` client. It's what turns to 503 when a copy starts shutting down, and that's what Step 6 relies on.

Both loops run as daemon threads in the gateway factory, in the real-services path only (the pattern that keeps test clients free of background threads): each loop sleeps in short slices against a stop event, so shutting the gateway down doesn't wait out a full interval.

## Step 4: choosing a copy for each request
<!-- bite: 86d3e0a1-cab2-4db1-8488-a8c8d0d46e8e -->

The proxy from API Gateway gains a pick. API Gateway's lesson built the streaming shape and its trap: the generator handed to `Response` runs **after the view returns, outside the request context**, so everything it needs is captured into locals first — and the copy and its release travel the same way, as plain locals, never as `g` or request proxies:

```python
def proxy(path):
    route = match_route("/" + path)                    # API Gateway's first-match table
    require_login(route.level)
    copy = None
    if route.target == "api":
        copy = upstreams.pick()                         # increments under the lock
        if copy is None:
            return problem(503, "unavailable", "No API copy is ready.")
        base = copy.url
    else:
        base = TARGETS[route.target]
    url = base + route.new_path
    method, headers, body = request.method, build_headers(), request.stream
    ctx = app.extensions["httpx"].stream(method, url, headers=headers, content=body)
    try:
        upstream = ctx.__enter__()
    except Exception:
        if copy is not None:
            upstreams.release(copy)
        raise

    def generate():
        try:
            yield from upstream.iter_raw()
        finally:
            upstream.close()
            if copy is not None:
                upstreams.release(copy)                 # every increment, exactly one release

    return Response(generate(), status=upstream.status_code, headers=out_headers)
```

Every proxied request parks one gateway thread for its upstream's whole life (API Gateway counted this: a slow API slows the front door). So *in flight* here literally means *parked gateway threads*, and least-in-flight is least-connections counted in the only currency a threaded gateway has. The kitchen stream in Step 5 parks its thread for as long as it stays open, which is exactly why it must be counted the whole time.

The gateway doesn't retry a failed request on another copy. A `POST /v2/orders` that reached a copy may have placed the order before the connection broke; resending it is the app's decision, with its idempotency key (Idempotency 1), not the gateway's. A refused connection (copy just died) *does* mark that copy down — set `healthy = False` under the lock before re-raising; the next 2-second check would catch it anyway.

## Seeing one sick copy
<!-- bite: a5391836-bf31-4792-acc8-dca523b6b4ef -->

Why count requests in flight instead of simply taking turns? Picture 1,000 requests over about 10 seconds, three copies, and copy 2 sick: its database connection is bad, and every answer takes about 2 seconds while healthy copies answer in about 20 ms. The split below comes from a seeded simulation asserted in this batch's diagram script (`scripts/diagrams/flask_batch11b.py`): taking turns gives the sick copy 333; fewest-in-flight gives it 6, because a healthy copy's count sits near zero while copy 2's stays pinned at its slow ceiling, so copy 2 only wins a pick in the rare instant both healthy copies happen to be busy. (The simulation is this subject's own, so its exact split differs from the sibling subjects' — the shape is the lesson, the 6 is ours, asserted.)

![1,000 requests in about 10 seconds to three copies with copy 2 sick at about 2 seconds per answer: taking turns sends 333 customers to the sick copy, while choosing the copy with the fewest requests in flight sends it 6, because healthy copies sit near zero in flight while the sick copy count stays pinned high.](../../../images/fl11b-sick-copy.svg)

The readiness check would eventually remove copy 2 too, but counting in flight reacts to the very next request.

## Step 5: the kitchen stream and the rider chat
<!-- bite: a0c3ca45-284b-46e6-97c7-d418cb7f3ba9 -->

Long connections are counted in flight for as long as they're open, so they spread across the copies like everything else. The kitchen stream (Real-time Updates 1) is one long streaming answer, and it *does* pass through the gateway as an ordinary stream (API Gateway proved this): its thread parks, its count stays up, and a copy holding many tablets looks busy — correctly.

Each stream stays on the copy it was opened on. That's fine because Real-time Updates 2 already passes every event through Redis pub/sub, so whichever copy holds Mama's tablet's stream gets the events made by the other two. When that copy is replaced in a deploy, its streams end, and the tablet's reconnect opens a new one on another copy; the stream resends from the last event id and snapshot (Real-time Updates 1's rule).

The rider chat (WebSockets 1) is the pinned Flask exception, stated plainly as API Gateway stated it: a WebSocket upgrade is not an HTTP request a WSGI gateway can stream, so chat still does not pass through this gateway — unlike the sibling subjects, whose proxies can hand the raw socket over. Three copies change nothing about that; the recorded fix remains a non-WSGI proxy in front, met again in CI and Deployment 2.

## Step 6: replacing copies one at a time
<!-- bite: 3e7224fc-8a2f-4c30-b5b8-f1426ce73b4c -->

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

Run it as `ops/roll.sh api-1 api-2 api-3`. (`COMPOSE_PROD=1` adds the production file, which CI and Deployment 2 uses.) The Compose services are the *same* `api-1/2/3` names from Step 1 — the roll script doesn't grow a second service list.

If `api-2`'s new version never becomes healthy, the rollout stops there. Two copies still serve: one new, one old. CI and Deployment 3's rules (expand and contract) are what make it safe for old and new to run side by side.

This works because Production Config and Docker 1's shutdown flips readiness to 503 the moment SIGTERM lands (the guarded signal handler clears the readiness event), and the gateway checks every 2 seconds — so it has stopped picking that copy well before gunicorn's graceful drain (`--graceful-timeout 30` in the Dockerfile) finishes the requests already inside. Nobody notices the deploy.

## The Python in this lesson
<!-- bite: 5afead06-a511-42e8-8203-7d7949ff6305 -->

1. **`socket.getaddrinfo` in a daemon thread**: sync DNS that returns *every* address for the alias. Blocking is safe here because the thread serves no requests, and the gateway's request threads never pay for it.
2. **`threading.Lock` around pick-and-count**: threaded Flask has no await-free stretch to hide in, so the increment happens inside the same locked section as the choice (Security 1's bucket lock, Observability 2's registry lock — this subject's oldest pattern, at the edge).
3. **Release in the generator's `finally`**: the streaming generator closes the upstream and releases the count on completion, error and client disconnect alike, so counts can't leak upward and starve a healthy copy forever. Everything it touches was captured as locals before `Response` existed (API Gateway's context trap, obeyed).
4. **Daemon threads with a stop event**: discovery and check loops are factory-started threads sliced against an event, stopped at `atexit` — the consumer-thread pattern, since Flask has no lifespan tasks to cancel.
5. **`min(healthy, key=in_flight)` under the lock**: the pick is one built-in call over a tiny list; tie-breaking to whichever the dict yields first is fine because counts churn constantly.

## Your project so far
<!-- bite: fb988e44-8dcc-45ec-af8f-65adef3f9165 -->

```text
mama-put/
├── compose.yaml                ← api-1/api-2/api-3 under the api alias (was: one api)
├── ops/roll.sh                 ← NEW: replace copies one at a time, stop if one never goes healthy
└── gateway/app/
    ├── upstreams.py            ← NEW: getaddrinfo discovery (5 s) + /readyz checks (2 s) + locked least-in-flight pick
    └── main.py                 ← proxy picks a copy per request; releases when the stream ends
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 51e31f29-3dc5-4453-9db6-ca6ba2b11941 -->

1. **Trusting DNS to load-balance.** Keep-alive pins connections to whichever copy answered first; DNS also knows nothing about health. Find, check, choose — in the gateway.
2. **Starting copies healthy.** A copy still warming up gets customers immediately. New copies start unhealthy until their first passing check.
3. **Lock-free counters in a threaded gateway.** The siblings' await-free mutation doesn't exist here: two request threads can interleave a read-modify-write. Count under a lock, held for arithmetic only.
4. **Retrying at the gateway.** A request that reached a copy may have committed. Resends are the client's idempotency-key decision, not the proxy's.
5. **Replacing all copies at once.** One bad copy becomes a total outage. One at a time, healthy-checked, stop on failure.

## Check your understanding
<!-- bite: eede7169-7154-4b01-a3e5-b4b7f0be43d8 -->

Try each one before you open the answer.

1. <!-- q: exact id="39234320" answer="333" -->
   1,000 requests, three copies, copy 2 sick (2 s/answer). Taking turns sends how many customers to copy 2?

   <details><summary>Answer</summary>

   333 (every third request, whatever copy 2's state). Fewest-in-flight sends it 6 in this subject's seeded simulation, because healthy copies sit near zero in flight while copy 2's count stays pinned at its slow ceiling.

   </details>

2. <!-- q: open id="6dd2b942" -->
   Why can't the gateway just rely on the `api` name resolving to three addresses and httpx picking one?

   <details><summary>Answer</summary>

   Keep-alive reuses connections, so DNS is only consulted when a connection opens — most requests ride existing connections to whichever copy answered first. And DNS knows nothing about health: a draining or stuck copy keeps its share. Hence explicit discovery, readiness checks, and per-request picking.

   </details>

3. <!-- q: mcq id="c40f0951" -->
   The in-flight counters use a lock here, unlike the event-loop siblings. Why?

   - [x] Gateway request threads run at the same time and can interleave the read-modify-write; there is no await-free stretch on a thread, so pick-and-count happens inside one locked section
   - [ ] Python ints are never atomic anywhere
   - [ ] DNS results are only safe under a lock
   - [ ] Gunicorn forbids unguarded counters

   <details><summary>Answer</summary>

   The lock replaces the loop's between-awaits guarantee with a thread guarantee: choose and increment in one locked section, release in another, and never hold it across a network call. Same count, honest synchronisation for this runtime.

   </details>

4. <!-- q: open id="1a4f7392" -->
   `api-2`'s new copy never becomes healthy during a roll. What does `roll.sh` do, and what serves traffic meanwhile?

   <details><summary>Answer</summary>

   It stops after 60 s and exits 1, leaving api-2's replacement unhealthy (thus unpicked — new copies start unhealthy) while api-1 (new) and api-3 (old) keep serving. Two copies is degraded capacity, not an outage; fixing api-2 and re-running resumes the roll.

   </details>

5. <!-- q: gap id="db3ebf3f" answers="readyz|ready" -->
   During a copy's shutdown, the gateway stops sending within one check interval because the copy's ___ endpoint already answers 503.

   <details><summary>Answer</summary>

   Its **readiness** endpoint (`/readyz`): the copy's SIGTERM handler flips it to 503 first, and the gateway's 2-second checks have long since stopped picking it before the graceful drain ends.

   </details>

## Practice
<!-- bite: 7f1a3566-eeb1-4517-884e-3143beba6f1e -->

1. Split compose's `api` into api-1/2/3 under the alias; teach the gateway discovery, checks and pick with the lock rules above.
2. Sick-copy drill: make one copy answer in 2 s (a debug sleep route on a scratch copy is fine), run 1,000 requests, and count per-copy hits in each copy's logs. Then roll all three with `ops/roll.sh` under load.

**Done when** DNS returns three addresses; the sick copy receives only a handful of 1,000 requests under fewest-in-flight (not ~333); a roll replaces all three with zero failed requests in the client log; and a copy killed mid-roll is excluded within one readiness interval.

## Before moving on
<!-- bite: 28d0cef3-e5c7-43b0-b0dc-c5cf9b49d132 -->

Three copies share one name, the gateway finds and checks them itself, picks the least busy, and deploys drain one at a time with the kitchen none the wiser.

But copies multiply assumptions: metrics scrape one name, the database has finite connections, photos live on one disk, gRPC pins one address, and per-process memory turns out to be fine in some places and a lie in others. Part 2 audits every one-copy assumption.

**Next:** [[backend/frameworks/flask/08-production/089-scaling-out-2|Scaling Out 2: Everything That Assumed One Copy]]. Metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy.

## Related
<!-- bite: 0fbeed94-a2b3-4bd6-9133-4589730cb3b8 -->

- [[backend/frameworks/flask/08-production/087-production-config-and-docker-3|Previous: Production Config and Docker 3]]
- [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]] — the proxy this lesson teaches to choose
- [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] — the readiness flip the drain rides on

## About this lesson
<!-- bite: dba021a1-ea10-44eb-911f-8ab339c3e775 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/088-scaling-out-1|Scaling Out 1]] in Flask idiom, and not run. Adaptations pinned: three named Compose services share the `api` alias (named, so `ops/roll.sh` can replace them one at a time over the same services); discovery/checking/choosing live **inside the gateway factory app** — sync `getaddrinfo` in a daemon thread every 5 s (failed lookups change nothing), sync httpx `/readyz` probes every 2 s (new copies start unhealthy), least-in-flight picking with **lock-guarded counters and the release in the streaming generator's `finally`** (the threaded spelling of the siblings' await-free counters; everything the generator touches captured as locals per API Gateway's request-context trap) — there is no lifespan and no asyncio DNS in this subject, stated aloud; streams stay pinned to their copy and reconnect elsewhere on drain, and the rider chat still cannot pass the WSGI gateway (API Gateway's pinned exception, restated). The sick-copy split (333 taking turns against 6 fewest-in-flight of 1,000) is asserted from this subject's own seeded simulation in `scripts/diagrams/flask_batch11b.py`, differing from the siblings' counts because the model is ours. No new documented routes: the pin stays **63**. Live risks queued: sync DNS result shapes in the container network, gateway counter behaviour under client disconnects mid-stream, readiness-probe cost at 2 s intervals across copies, and `roll.sh` health polling against Compose's health states.
- **Level:** Advanced. Part 1 of 2 on scaling out, in [[backend/frameworks/flask/index|Flask]]. Covers three API copies under one DNS alias, why DNS alone doesn't load-balance, gateway-side discovery/checking/least-in-flight choice with lock-guarded threaded counters, long-lived connections across copies (and the WebSocket exception), and one-at-a-time rolling replacement with drain-before-stop.
