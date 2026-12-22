---
id: 145bfd9f-57d9-4d8d-96d4-bc6452fa3f64
---

# Scaling Out 1: Three Copies Behind the Gateway

**Scaling out means running several copies of the same program behind one name, so capacity grows by adding copies rather than by making one copy bigger — and losing one copy degrades service instead of ending it.**

## Before you start
<!-- bite: 3e7651d0-da73-4012-bc8d-c733dc79f1de -->

You should have the gateway from [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]], health endpoints from [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], and the Compose stack from [[backend/frameworks/fastapi/08-production/087-production-config-and-docker-3|Production Config and Docker 3]].

After this lesson you will be able to:

1. Run three API copies under one `api` DNS alias in Compose.
2. Teach the gateway to *find* (asyncio DNS), *check* (`/readyz`) and *choose* (least in-flight) copies itself — with counters that are safe because they mutate only between awaits.
3. Replace copies one at a time with `ops/roll.sh`, draining via readiness before SIGTERM.

## What scaling out means
<!-- bite: 2219dec9-d163-4cba-a8ca-10371d74f865 -->

One API copy handled lunch. Mama is opening two more branches, and Load Testing 2 found the breakpoint at 200 requests a second for *one* copy. So how do three copies share one name, stay healthy, and get replaced one at a time? Stateless requests (our whole API, by design since the sessions-are-tokens lessons) can land on any copy. Long-lived ones (streams, sockets) stay where they opened and reconnect elsewhere when that copy goes.

This is part 1 of 2. Here: three copies, gateway discovery/checking/choosing, and one-at-a-time replacement. Part 2 audits everything that assumed one copy: metrics, connection budgets, photos, gRPC, per-copy state.

## Where we stopped
<!-- bite: 4da0bb6a-8ce8-4779-ace5-59e19e9bd366 -->

Load Testing 2's breakpoint: one API copy saturates at about 200 requests a second (loop-bound, as Profiling taught). The gateway forwards everything to the single `api` container. One copy means one point of saturation *and* one point of failure: replacing it for a deploy means seconds where nothing is ready.

## Think of it like this
<!-- bite: b5af73d4-ed27-4017-a303-30e09317adf7 -->

Mama's single pot serves lunch. For two branches she doesn't buy a pot three times bigger; she hires two more cooks, each with their own pot, taking tickets from one queue. When a cook steps out, the others take the next tickets. When the gas man comes, cooks swap one at a time, so the queue never notices.

**Where the picture stops working.** Cooks can see the queue. Our copies can't see each other — only the ticket-giver (the gateway) sees all three queues at once. That's why the *gateway* does the counting, and why its counts must be cheap enough to touch on every request.

## Terms used in this lesson
<!-- bite: ebdc60e4-3e6e-403b-b860-fe37cc53c31f -->

1. **Copy (replica)**: This is one running instance of the same service and image, indistinguishable to clients.
2. **Alias**: This is a second DNS name for several containers at once (`api` → three addresses in Compose).
3. **Least in-flight**: This is choosing, per request, the healthy copy with the fewest requests currently running on it.
4. **Drain**: This is removing a copy from rotation (readiness 503) and waiting for it to stop *listening* only after new requests have stopped arriving.

## Step 1: three copies under one name
<!-- bite: eb70a423-ba6d-4ec4-9d0f-86c8bb5abc26 -->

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
    test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/readyz')\""]
    interval: 10s
    start_period: 20s

services:
  api-1: { <<: *api }
  api-2: { <<: *api }
  api-3: { <<: *api }
```

Why three named services and not `deploy: replicas: 3`? Because Step 6 replaces them **one at a time**, and Compose can only do that to services it can name. The alias gives them one name for everyone else.

Ask DNS what `api` means now (from inside any container on the network):

```bash
docker compose exec gateway python -c "import socket; print(socket.gethostbyname_ex('api')[2])"
# ['172.18.0.7', '172.18.0.8', '172.18.0.9']
```

Three addresses, in a different order each time you ask. The gateway's `depends_on` changes from `api` to all three.

## Step 2: why "just use the name" isn't enough
<!-- bite: 7c8e7834-5dee-43bf-8f19-20ff7c78cc13 -->

The gateway already sends to `http://api:8000`. Doesn't DNS share the load by itself? Badly. The gateway keeps connections open and reuses them (keep-alive, which is good for speed), so the name is only looked up when a **new** connection opens. Most requests ride on connections already made, to whichever copy the first lookups happened to return. And DNS knows nothing about health: a copy that's shutting down, or stuck, keeps getting its share.

So the gateway does three jobs itself: **find** the copies, **check** them, and **choose** one for each request.

## Step 3: finding and checking — inside the gateway app
<!-- bite: ed84a34d-08a5-4da0-83e6-91f14cf36a99 -->

`gateway/app/upstreams.py`. Discovery is asyncio DNS (`loop.getaddrinfo`) on an interval; checking is `GET /readyz` per copy (`httpx`, 1-second timeout — the batch-7 lifespan client's discipline, per copy). The counters are plain ints mutated only between awaits: on one event loop, coroutines switch only at `await` points, so `copy.in_flight += 1` followed (after no await) by the pick can't interleave with another request's mutation. **That is why no lock is needed** — the same rule Calling Safely 2 stated for the breaker, applied at the gateway. (Across *processes* it would be wrong, which is why each gateway copy counts its own view and nobody pretends otherwise.)

```python
import asyncio
import time


class Copy:
    def __init__(self, url: str):
        self.url = url
        self.in_flight = 0
        self.healthy = False          # a new copy starts unhealthy: no traffic until checked


class Upstreams:
    def __init__(self, host: str, port: int, client: httpx.AsyncClient):
        self._host, self._port, self._client = host, port, client
        self._copies: dict[str, Copy] = {}

    async def refresh(self) -> None:                      # every 5 s: which copies exist?
        loop = asyncio.get_running_loop()
        try:
            infos = await loop.getaddrinfo(self._host, self._port, proto=socket.IPPROTO_TCP)
        except OSError:
            return                                      # a DNS hiccup: keep the list we had
        ips = {info[4][0] for info in infos}
        for ip in ips:
            self._copies.setdefault(ip, Copy(f"http://{ip}:{self._port}"))
        for ip in list(self._copies):
            if ip not in ips:
                del self._copies[ip]

    async def check(self) -> None:                        # every 2 s: which copies are ready?
        async def probe(copy):
            try:
                r = await self._client.get(f"{copy.url}/readyz", timeout=1.0)
                copy.healthy = r.status_code == 200
            except Exception:
                copy.healthy = False
        await asyncio.gather(*(probe(c) for c in self._copies.values()))

    def pick(self) -> Copy | None:                        # healthy copy with fewest in flight
        healthy = [c for c in self._copies.values() if c.healthy]
        return min(healthy, key=lambda c: c.in_flight, default=None)
```

Three details matter:

1. **A new copy starts unhealthy.** It gets no requests until its first readiness check passes, so a copy still connecting to Postgres is never sent a customer.
2. **A failed lookup changes nothing.** Forgetting every copy because DNS hiccuped once would turn a small problem into an outage.
3. **Readiness, not liveness.** `/readyz` is Production Config 1's "send me traffic" check. It's what turns to `503` when a copy starts shutting down, and that's what Step 6 relies on.

Both loops run as lifespan tasks in the gateway app (batch 11a's internal-server pattern): `asyncio.create_task` handles stored on app state, cancelled at shutdown — never unreferenced tasks (Profiling's lesson).

## Step 4: choosing a copy for each request
<!-- bite: 4105b990-4da9-4a23-8829-ff7fb3a63ebb -->

The proxy from API Gateway gains a pick: choose before building the upstream request, count in flight until the streamed response finishes (the count is decremented in a `finally` — cancellation-safe, because `finally` runs on disconnect too):

```python
copy = upstreams.pick()
if copy is None:
    return problem_response(503, "unavailable", "No API copy is ready.")
copy.in_flight += 1                       # await-free stretch: atomic on this loop
try:
    upstream_request = http_client.build_request(request.method, f"{copy.url}/{path}", headers=headers, content=request.stream())
    upstream_response = await http_client.send(upstream_request, stream=True)
    return StreamingResponse(upstream_response.aiter_raw(), status_code=upstream_response.status_code)
finally:
    copy.in_flight -= 1
```

(With the streaming `BackgroundTask` closing the upstream response, the decrement in `finally` should hang off the response completing — in code, decrement in the `StreamingResponse`'s background callback so the count covers the whole streamed body, not just the headers. The assertion that matters is the invariant: every increment has exactly one decrement, including on error and disconnect paths.)

The gateway doesn't retry a failed request on another copy. A `POST /v2/orders` that reached a copy may have placed the order before the connection broke; resending it is the app's decision, with its idempotency key (Idempotency 1), not the gateway's. A refused connection (copy just died) *does* mark that copy down immediately (`healthy = False`) — the next 2-second check would catch it anyway; this just doesn't wait.

## Seeing one sick copy
<!-- bite: d9146a80-f8b1-4d8d-bced-a375901f3069 -->

Why count requests in flight instead of simply taking turns? Picture 1,000 requests over 10 seconds, three copies, and copy 2 sick: its database connection is bad, and every answer takes 2 seconds. The split below is asserted from the shared model (`lb_pick`: round robin gives the sick copy 333; least-in-flight gives it 5 — compute: healthy copies finish in 20 ms, so their in-flight count is ~0 almost always, and copy 2 only wins a pick when both others happen to be busy).

![1,000 requests in 10 s to three copies, copy 2 sick and taking 2 s per answer: round robin sends 333 customers to the sick copy, least in-flight sends 5; the gateway finds copies by asyncio DNS every 5 s, checks /readyz every 2 s, and its counters mutate only between awaits](../../../images/fa-lb-sick.svg)

Taking turns (**round robin**) gives copy 2 every third request whatever happens, so 333 customers wait 2 seconds. **Least in flight** notices the requests piling up there: a healthy copy answers in 20 ms and has almost nothing in flight, so copy 2 only gets a request when the others are just as busy. Five customers wait. The readiness check would eventually remove copy 2 too, but counting in flight reacts to the very next request.

## Step 5: the kitchen stream and the rider chat
<!-- bite: 693c3a59-65f0-4094-8fb4-b419960dc044 -->

Long connections (Real-time Updates 1's kitchen stream, the rider chat's WebSocket) are counted in flight for as long as they're open, so they spread across the copies like everything else. Each stays on the copy it was opened on. That's fine because Real-time Updates 2 and WebSockets 2 already pass every event through Redis pub/sub, so whichever copy holds Mama's tablet's stream gets the events made by the other two.

When that copy is replaced in a deploy, its streams end, and the tablet's reconnect (with jitter, from WebSockets 2) opens a new one on another copy. Nothing is lost: the stream resends from the last event id / snapshot (Real-time Updates 1's rule).

## Step 6: replacing copies one at a time
<!-- bite: 1c421c37-3af9-4153-a8b3-c1be74d383c6 -->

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

This is why Production Config and Docker 1's shutdown says "not ready" and **waits 5 seconds** before it stops listening. The gateway checks every 2 seconds, so it has stopped sending new requests well before the copy closes its door. Requests already inside finish normally. Nobody notices the deploy.

## The Python in this lesson
<!-- bite: 39db2786-4e84-4850-9465-8a31fa8d43f7 -->

1. **`loop.getaddrinfo(host, port)`**: asyncio's DNS — returns *every* address for the alias, which is what discovery needs (sync `socket.gethostbyname` would block the gateway's loop).
2. **Counters mutated only between awaits**: `in_flight += 1` / `-= 1` with no `await` in between the read-modify-write means no other coroutine can interleave. One loop, no lock — the breaker lesson applied at the edge.
3. **`finally` decrements**: disconnects and cancellations still run `finally`, so counts can't leak upward and starve a healthy copy forever.
4. **Lifespan-held tasks**: discovery and check loops are stored on app state and cancelled at shutdown — the Profiling rule against unreferenced tasks, obeyed in our own gateway.
5. **`min(healthy, key=in_flight)`**: the pick is one built-in call over a tiny list; tie-breaking to the first copy is fine because in-flight counts churn constantly.

## Your project so far
<!-- bite: 82f91f77-a57d-48a3-a9b6-3bc0225efcbc -->

```text
mama-put/
├── compose.yaml                ← api-1/api-2/api-3 under the api alias (was: one api)
├── ops/roll.sh                 ← NEW: replace copies one at a time, stop if one never goes healthy
└── gateway/app/
    ├── upstreams.py            ← NEW: getaddrinfo discovery (5 s) + /readyz checks (2 s) + least-in-flight pick
    └── main.py                 ← proxy picks a copy per request; counts until the stream finishes
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 819d6ef8-f48a-47ff-914b-8beb2f49ea54 -->

1. **Trusting DNS to load-balance.** Keep-alive pins connections to whichever copy answered first; DNS also knows nothing about health. Find, check, choose — in the gateway.
2. **Starting copies healthy.** A copy still warming up gets customers immediately. New copies start unhealthy until their first passing check.
3. **Locking counters that can't race.** On one loop, await-free mutations are atomic; a lock adds ceremony and a new way to deadlock across awaits. (The inverse mistake — counters shared across *threads/processes* without a lock — is the real bug to avoid.)
4. **Retrying at the gateway.** A request that reached a copy may have committed. Resends are the client's idempotency-key decision, not the proxy's.
5. **Replacing all copies at once.** One bad copy becomes a total outage. One at a time, healthy-checked, stop on failure.

## Check your understanding
<!-- bite: 8f779499-e6ab-49d8-b495-bf062e2e512c -->

Try each one before you open the answer.

1. <!-- q: exact id="97f94fbd" answer="333" -->
   1,000 requests, three copies, copy 2 sick (2 s/answer). Round robin sends how many customers to copy 2?

   <details><summary>Answer</summary>

   333 (every third request, whatever copy 2's state). Least-in-flight sends 5, because healthy copies sit near zero in flight while copy 2's count stays pinned at its slow ceiling.

   </details>

2. <!-- q: open id="d84b3d85" -->
   Why can't the gateway just rely on the `api` name resolving to three addresses and httpx picking one?

   <details><summary>Answer</summary>

   Keep-alive reuses connections, so DNS is only consulted when a connection opens — most requests ride existing connections to whichever copy answered first. And DNS knows nothing about health: a draining or stuck copy keeps its share. Hence explicit discovery, readiness checks, and per-request picking.

   </details>

3. <!-- q: mcq id="4ad8c167" -->
   The in-flight counters use no lock. Why is that safe here, and when would it stop being safe?

   - [x] Mutations happen in await-free stretches on one event loop, so no coroutine can interleave a read-modify-write; it would break under threads/processes sharing the counter
   - [ ] Python ints are atomic across threads
   - [ ] `asyncio` locks are implicit in `+=`
   - [ ] The gateway is single-threaded by uvicorn default

   <details><summary>Answer</summary>

   Coroutines switch only at `await` points. Between the check and the increment there's no await, so the mutation is atomic *on this loop*. Share the counter across threads or processes and you need real synchronisation — the same boundary as the breaker lesson.

   </details>

4. <!-- q: open id="233f6192" -->
   `api-2`'s new copy never becomes healthy during a roll. What does `roll.sh` do, and what serves traffic meanwhile?

   <details><summary>Answer</summary>

   It stops after 60 s and exits 1, leaving api-2's replacement unhealthy (thus unpicked — new copies start unhealthy) while api-1 (new) and api-3 (old) keep serving. Two copies is degraded capacity, not an outage; fixing api-2 and re-running resumes the roll.

   </details>

5. <!-- q: gap id="cfa20406" answers="readyz|ready" -->
   During a copy's shutdown, the gateway stops sending within one check interval because the copy's ___ endpoint already answers 503.

   <details><summary>Answer</summary>

   Its **readiness** endpoint (`/readyz`): the copy flips it to 503 first, waits 5 s, and only then stops listening — the gateway's 2-second checks have long since stopped picking it.

   </details>

## Practice
<!-- bite: 3d482bb9-1db4-4eef-a1e4-3d1ee981919c -->

1. Split compose's `api` into api-1/2/3 under the alias; teach the gateway discovery/checks/pick with the counter rules above.
2. Sick-copy drill: make one copy answer in 2 s (a debug sleep route on a scratch copy is fine), run 1,000 requests, and count per-copy hits in each copy's logs. Then roll all three with `ops/roll.sh` under the lunch-rush load.

**Done when** DNS returns three addresses; the sick copy receives ~5 of 1,000 requests under least-in-flight (vs ~333 under a round-robin scratch build); a roll replaces all three with zero failed requests in k6's report; and a copy killed mid-roll is excluded within one readiness interval.

## Before moving on
<!-- bite: 03deba3f-2ec0-4eed-ba47-7aff7b5a90a9 -->

Three copies share one name, the gateway finds and checks them itself, picks the least busy, and deploys drain one at a time with the kitchen none the wiser.

But copies multiply assumptions: metrics scrape one name, the database has finite connections, photos live on one disk, gRPC pins one address, and per-copy memory turns out to be fine in some places and a lie in others. Part 2 audits every one-copy assumption.

**Next:** [[backend/frameworks/fastapi/08-production/089-scaling-out-2|Scaling Out 2: Everything That Assumed One Copy]]. Metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy.

## Related
<!-- bite: 68ba1a3e-4730-44af-9472-5701d8bfbab6 -->

- [[backend/frameworks/fastapi/08-production/087-production-config-and-docker-3|Previous: Production Config and Docker 3]]
- [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]] — the proxy this lesson teaches to choose
- [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] — the readiness flip the drain rides on

## About this lesson
<!-- bite: 55cc6dd0-1e70-4b9e-ab63-243c1369fb62 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/088-scaling-out-1|Scaling Out 1]] in FastAPI/gateway idiom, and not run. Adaptations pinned: three named Compose services share the `api` alias (named, so `ops/roll.sh` can replace them one at a time over the same services); discovery/checking/choosing live **inside the gateway app** — asyncio `getaddrinfo` every 5 s (failed lookups change nothing), `/readyz` probes every 2 s (new copies start unhealthy), least-in-flight picking with plain-int counters mutated only in await-free stretches (the one-loop safety rule from Calling Safely 2, stated in-lesson, with the decrement in `finally` so disconnects can't leak counts); the sick-copy split (333 round-robin vs 5 least-in-flight of 1,000) is asserted from the shared Express `lb_pick` model; streams/sockets stay pinned to their copy and reconnect elsewhere on drain. Live-check risks: `getaddrinfo` result shapes and ordering in the container network, gateway counter behaviour under cancellation of streamed responses, readiness-probe load at 2 s intervals across copies, and `roll.sh` health polling against Compose's health states.
- **Level:** Advanced. Lesson 88, part 1 of 2 on scaling out, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers three API copies under one DNS alias, why DNS alone doesn't load-balance, gateway-side discovery/checking/least-in-flight choice with lock-free counters, long-lived connections across copies, and one-at-a-time rolling replacement with drain-before-stop.
