---
id: 9309f30d-2cbf-4b1a-b4fd-2f59709d1c8a
---

# API Gateway: One Front Door

**An API gateway is one server that sits in front of all your services and is the only one the outside world talks to.**

## Before you start
<!-- bite: a197be94-311d-47a6-8e3f-4574504c19c7 -->

You should have both services and the service tokens from [[backend/frameworks/fastapi/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]], and the notification platform's admin and receipt routes from [[backend/frameworks/fastapi/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]].

The idea is taught in the core's [[backend/12-microservices/08-api-gateways/index|API Gateways]]; this lesson builds Mama Put's.

After this lesson you will be able to:

1. Put one gateway in front of both services, routing by path.
2. Do the jobs every request needs once, at the edge: request ids, clean headers, CORS, size limits and a coarse rate limit.
3. Check logins at the gateway without letting it make logins, by moving user tokens to a key pair.
4. Pass WebSockets and event streams through, and say what must never go in a gateway.

## What an API gateway is
<!-- bite: 05dbbe11-48d6-433c-aa6c-50148e5a404a -->

Ada's phone talks to the API. But her notification settings now live in the notifications service, Funke's template page is there too, and the SMS provider has to reach it with delivery receipts. Should the phone know about two servers, each with its own CORS, rate limits and login checks? Or should there be one front door? **An API gateway sends each request to the right service, and does the jobs every request needs (ids, headers, CORS, limits, a first login check) in one place, so no service can forget them.** It's a reverse proxy with opinions. It doesn't decide anything about orders or messages; the services behind it still do all of that.

## Where we stopped
<!-- bite: 4e8fd359-11f7-4e51-af15-856f3480df0b -->

Count Mama Put's front doors after the notification platform:

1. **The API**, `:8000`: REST v1 and v2, GraphQL, MCP, short links, the kitchen stream, the rider chat.
2. **Notifications**, `:8100`, which now has routes outsiders need:
   1. `GET` and `PUT /preferences`: Ada choosing WhatsApp before SMS, and turning marketing on or off. Notifications owns preferences, so the route lives there.
   2. `POST /providers/{channel}/receipts`: delivery receipts from the SMS, WhatsApp and email providers.
   3. `/admin/templates` and `/admin/deliveries`: Funke's pages, which Splitting Out 4 left "internal network only, for now".

Two doors means the phone app knows two hosts, CORS is set up twice, rate limits are counted twice, and every security habit from Security 1 and 2 has to be remembered twice. Worse, notifications was written as an internal service. It has never had the security headers, a login check, or a rate limit.

## Think of it like this
<!-- bite: d058c2f7-df74-4930-a05d-c2966be46851 -->

A Lagos estate has one gate, and a gateman. Every visitor comes through it, whichever house they want.

The gateman asks where you're going and points you to the right street. He writes your name in the book. He doesn't let you bring in a lorry. If you say you're visiting the Okafors, he may ask to see that you're expected. But he doesn't let you **into** the Okafors' house: they still open their own door, and they still check who you are.

**Where the picture stops working.** A gateman who's bribed lets in anyone. Our gateway is a program we wrote: its danger isn't bribery but bugs and too much power. So it gets exactly the power it needs (it can check a login, but not create one), and every house keeps its own lock.

## Terms used in this lesson
<!-- bite: 4637ab4a-f1b6-49d1-8089-ed49c565313a -->

1. **Reverse proxy**: This is a server that receives requests and passes them on to another server, then passes the answer back. The client only ever sees the proxy.
2. **Edge**: This is the outer boundary of a system, where requests from the internet first arrive.
3. **Route table**: This is the gateway's list of which paths go to which service.
4. **Spoofed header**: This is a header a client sets to pretend to be something it isn't, such as `X-Mama-Put-Service: notifications`.
5. **JWKS**: This is a JSON Web Key Set, a public list of the keys that can check a service's tokens, usually served at `/.well-known/jwks.json`.

## Step 1: a gateway service — a second FastAPI app
<!-- bite: 89bbad78-e775-4d47-9488-b334b48bcb50 -->

A new workspace member, `gateway/`, with its own `pyproject.toml` (`fastapi`, `uvicorn`, `httpx`, `pyjwt`, `redis`) and its own small FastAPI app. Why build it ourselves instead of using Kong or Envoy? Because this subject builds its infrastructure in code it can read, and a small gateway shows every job a gateway does. Step 6 says when to buy one instead.

The route table is plain data, first match wins (like route order everywhere in this subject, the catch-all is last):

```python
ROUTES = [
    # prefix, target, auth, strip_prefix
    ("/notifications", "notifications", "user", True),        # /preferences
    ("/admin/notifications", "notifications", "staff", True), # -> /admin/...
    ("/providers", "notifications", "none", False),           # signed by the provider
    ("/", "api", "none", False),                              # the API checks its own routes
]
```

There's no route to anything internal: the API's gRPC port, metrics and health checks aren't in the table, so the gateway answers 404 for them, whatever path tricks a client tries.

## Step 1 (continued): proxying, streaming honestly
<!-- bite: a0e65077-f8fe-4a00-8560-a8aa4aaded28 -->

`gateway/app/main.py`. The proxy is `httpx.AsyncClient` used in streaming mode on both sides — request body streamed in, response body streamed out, nothing buffered whole in the gateway. That is not a nicety: Paystack's webhook and the providers' receipts are checked against the **raw** bytes (Payments and Webhooks 2), and a gateway that parsed, held, or re-sent a body could change bytes and break every signature. Streaming passes bytes through untouched, and a 100 MB upload never sits in gateway memory.

```python
@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy(request: Request, path: str):
    route = match_route(f"/{path}")
    if route is None:
        return problem_response(404, "route-not-found")
    target = TARGETS[route.target]
    upstream_path = path[len(route.prefix):] if route.strip else path
    headers = clean_headers(request.headers)          # step 2: drop spoofed/internal headers

    upstream_request = http_client.build_request(
        request.method, f"{target}/{upstream_path}",
        headers=headers, params=request.query_params,
        content=request.stream(),                      # async iterator: body flows, never buffered
    )
    upstream_response = await http_client.send(upstream_request, stream=True)
    return StreamingResponse(
        upstream_response.aiter_raw(),                 # chunks flow back as they arrive
        status_code=upstream_response.status_code,
        headers=passthrough_headers(upstream_response.headers),
        background=BackgroundTask(upstream_response.aclose),
    )
```

The client is built in the gateway's lifespan (the batch-1 rule, third app now), with per-target timeouts: 10 seconds normally, and no timeout for the kitchen stream's path, whose whole point is a response that never ends (Step 4).

## Seeing the routes
<!-- bite: 5b3da1ad-f424-4cb2-b534-777b6e233769 -->

Six requests and where each one goes.

![The gateway's route table, first match wins: GET /notifications/preferences goes to notifications as /preferences after a user login check; PUT /admin/notifications/templates/receipt/email goes to notifications as /admin/templates/receipt/email after a staff check; POST /providers/sms/receipts goes to notifications unchanged with no login check; GET /v2/menu and GET /l/4c92 go to the API unchanged; the gateway is itself a FastAPI app reached through one lifespan-built httpx client, streaming bodies both ways](../../../images/fa-gateway-routes.svg)

## Step 2: the jobs every request needs
<!-- bite: 2bfbeadb-ddbe-498c-aee5-0091d47a851a -->

The edge chain, in this order — implemented as the gateway app's middleware and route guards, reusing the components earlier lessons built rather than re-deriving them:

1. **A request id.** If the request has `X-Request-Id` and it looks like one of ours (a UUID), keep it; otherwise make a new one. Set it on the request going in and on the answer going out — the same middleware shape as the API's, factored into `gateway/app/edge.py` so both apps could share it. Observability 1 follows this id through every service.
2. **Remove headers clients must never set.** Anything starting `x-mama-put-` is internal; so is `x-forwarded-*`, which the proxy rebuilds itself. A client that sends `X-Mama-Put-Service: notifications` is trying something, and the header is deleted before the request goes anywhere.
3. **The security headers**, once, for every service's answers, with Security 2's exact header set (the gateway's middleware sets them; the API's own copy is then removed, so answers are written once).
4. **CORS**, once, with Security 2's allow-list of Mama Put's own websites (Starlette's `CORSMiddleware` on the gateway app). CORS set up in two places is how you get two different answers.
5. **A coarse rate limit per IP**: 600 requests per 15 minutes, counted with Caching with Redis 2's `RedisRateLimiter` backend, so three copies of the gateway share one count. It's a floor against floods. The **login** limit stays in the API, because only the API knows what a failed password is.
6. **A body size limit**, by the `Content-Length` header: over 2 MB (the photo upload limit from Security 2) gets `413` before a byte is proxied. Bodies with no length are cut off by the services' own limits, which stay.

None of these is a business rule. That's the test for whether something belongs here: would every service want it, the same way?

## Step 3: a login check that can't make logins
<!-- bite: 94f05035-1947-4725-a99e-44ed33e525f6 -->

`requireLogin("user")` on `/notifications` means: no valid customer token, no entry. The gateway can't wave through a request the service would refuse anyway; it just refuses it earlier, before notifications has to think about it. Inside the gateway's own FastAPI app the check is an ordinary dependency — this is the one place the `Depends` chain *does* run, because the gateway is a FastAPI app, not a mount:

```python
async def require_login(request: Request, level: str):
    if level == "none":
        return
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    if not token:
        raise AppError("unauthenticated", "login-required", "Please log in first.")
    payload = verify_with_jwks(token)                    # below
    if level == "staff" and payload["role"] not in ("staff", "admin"):
        raise AppError("forbidden", "staff-only", "Staff only.")
```

There's a problem. Authentication 2 signs access tokens with **one secret** (HS256). Anyone who can **check** a token with that secret can also **make** one. Giving the secret to the gateway and to notifications would mean three programs that can mint a staff token, and a bug in any of them leaks the power to log in as anyone.

So user tokens move to a **key pair**, like Calling Safely 3's service tokens: the API signs with an ES256 private key that only it has, and publishes the public half:

```python
@app.get("/.well-known/jwks.json", include_in_schema=False)
async def jwks():
    return JSONResponse({"keys": [public_jwk]}, headers={"Cache-Control": "public, max-age=300"})
```

The gateway (and notifications) fetch it with PyJWT's `PyJWKClient` — MCP in Production 1's mechanism, caching keys and refetching on rotation:

```python
jwks_client = PyJWKClient(f"{API_URL}/.well-known/jwks.json")

payload = jwt.decode(token, jwks_client.get_signing_key_from_jwt(token).key,
                     algorithms=["ES256"], issuer="mama-put-api", audience="mama-put-app")
```

**The gateway passes the token on, untouched, and adds nothing.** Notifications checks the same token again, against the same public key, and reads the customer's id from it. Why check twice? Because if the gateway trusted itself and sent `X-User-Id: 7` instead, any route a bug left out of the table, or anyone who reached a service directly on the internal network, could claim to be anyone. Every service keeps its own lock.

## Step 3 (continued): switching algorithms without logging everyone out
<!-- bite: 6184cf45-b599-4995-89a3-643fe21de0f8 -->

Changing how tokens are signed is a live change: phones are holding HS256 tokens right now. The safe order, the expand-and-contract habit:

1. **Expand.** The API **checks** both: ES256 with the new public key, or HS256 with the old secret. It still **signs** HS256. Deploy.
2. **Switch.** The API signs ES256. New logins and refreshes get the new kind. Deploy.
3. **Wait** one access-token lifetime, 15 minutes, so every HS256 token has expired. (Refresh tokens aren't JWTs, Authentication 2; they're random strings in the database, so they don't change.)
4. **Contract.** Remove HS256 checking and delete the secret. Only now turn on the gateway's `require_login`, which only knows ES256.

Do step 4 too early and phones with old tokens are refused until they refresh; do it in this order and nobody notices.

## Step 4: WebSockets and streams
<!-- bite: 3d829883-1952-4da3-ad0e-f62f9323dea9 -->

Two kinds of request don't fit the httpx proxy, and both are the API's. `httpx` has no WebSocket client, so streaming-proxying `httpx` honestly covers HTTP only — the kitchen SSE (a long HTTP response) fits Step 1's streaming with no timeout on that path and nothing buffering answers, so each event reaches the tablet when it's sent. The rider chat (WebSockets 1) needs its own relay in the gateway:

```python
@app.websocket("/v2/chat")
async def chat_relay(gateway_ws: WebSocket, ticket: str = "", after: str = "0"):
    await gateway_ws.accept()
    async with websockets.connect(f"{API_WS_URL}/v2/chat?ticket={ticket}&after={after}") as upstream:
        async def pump_to_api():
            async for message in gateway_ws.iter_text():
                await upstream.send(message)

        async def pump_to_client():
            async for message in upstream:
                await gateway_ws.send_text(message)

        tasks = [asyncio.create_task(pump_to_api()), asyncio.create_task(pump_to_client())]
        try:
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for t in tasks:
                t.cancel()
```

The API still does all of WebSockets 1's checks before it answers `101` — the gateway relay adds nothing but the pumps (and the edge header cleaning on the way in). Disconnect on either side cancels both pumps; every open has a close, here as tasks cancelled in `finally`.

## Step 5: what changes behind it
<!-- bite: 2abf6a0f-aa8a-4342-a4f8-5ba0c8ce47f5 -->

1. **Only the gateway is published.** The API and notifications stop listening on the outside network; in Compose (Production Config and Docker 3) their `ports` go away and the gateway's `8080` is the one door. CI and Deployment 2's Caddy then sends HTTPS traffic to the gateway, not to the API.
2. **`trust proxy` / forwarded-for hops** in the API becomes the number of proxies in front of it: 1 (the gateway) in development, 2 (Caddy, then the gateway) in production. Get it wrong and Security 2's client-IP logic counts the gateway's address instead of the customer's.
3. **The API's own CORS and global rate limit are removed** (the gateway does them once). Its login limit stays.
4. **The phone app and websites use one host**, `api.mamaput.example` (the gateway), for everything.
5. **Notifications** gets Security 1 and 2's habits where they still apply inside it: the security headers are now the gateway's job, but its own body-size limits and its own token check stay.

## Step 6: what never goes in a gateway
<!-- bite: dc8f698c-732b-4877-9628-a854a91e8fb6 -->

The gateway is the one program every request passes through, so whatever is in it is in everyone's way. Keep out:

1. **Business rules.** "Customers can't order after 22:00" belongs in the orders service. A rule in the gateway is a rule the service's own tests never see.
2. **Joining data from several services.** A route that calls the API and notifications and stitches the answers together is a **backend for frontend** (BFF), a service of its own with its own owner. Put it behind the gateway if you need one, not inside it.
3. **Being the only lock.** Covered in Step 3: services check logins themselves.
4. **Anything slow, or anything buffering.** Every millisecond — and every held byte — here is added to every request. The proxy streams; it never collects.

**Build or buy?** For a real system, an off-the-shelf gateway usually wins: Caddy or NGINX for routing and TLS, Envoy or Kong for richer rules, or the cloud's own (AWS API Gateway, Azure API Management). They're faster, better tested, and configured instead of programmed. Mama Put's gateway is small enough to read in one sitting, which is why it's FastAPI here; if it grows past routing and the six edge jobs, that's the sign to replace it.

## The Python in this lesson
<!-- bite: d5e76b23-c8ef-4aba-a488-2a7191105946 -->

1. **`client.send(request, stream=True)` + `aiter_raw()`**: httpx's streaming pair — the response body downloads chunk by chunk as it's produced, and `BackgroundTask(aclose)` releases the connection when the stream ends. Nothing is held whole in memory on either side.
2. **`content=request.stream()`**: The request body is an async iterator of chunks from the client; `httpx` pulls it through. A gateway that instead read `await request.body()` would buffer uploads whole — and break nothing, but learn nothing either.
3. **A catch-all route with a table lookup**: `{path:path}` receives everything; the *first matching prefix* in `ROUTES` decides, so ordering in plain data is the routing policy — reviewable in one glance.
4. **`PyJWKClient` in the gateway**: the checker holds only public keys. It can refuse a login; it cannot mint one — the whole point of the ES256 switch.
5. **Two pumps + `FIRST_COMPLETED`**: the WebSocket relay ends when either direction ends; cancelling both tasks in `finally` is the close for every open.

## Your project so far
<!-- bite: 9553b906-09d4-4e21-b20b-4cae3672d52f -->

```text
mama-put/
├── gateway/                      ← NEW workspace app: third FastAPI application
│   └── app/
│       ├── main.py               ← route table proxy (httpx streaming), chat relay, kitchen stream path
│       └── edge.py               ← NEW: request id, header cleaning, security headers, CORS, IP limit, size cap
├── api/
│   ├── app/factory.py            ← publishes /.well-known/jwks.json; signs ES256 after the expand step
│   └── (cors + global limit removed; login limit stays)
└── notifications/                ← verifies tokens itself (ES256 JWKS); /preferences routes behind the gateway
```

Only the new and changed files are shown. The API's OpenAPI pin is untouched by the gateway (its own app, its own document): **118**.

## Common mistakes
<!-- bite: d1e0c2f3-0bdd-4e96-b691-2a943e106d33 -->

1. **Buffering bodies in the proxy.** Parsed-and-resent JSON voids raw-body signatures (Paystack, provider receipts) and holds whole uploads in memory. Stream both directions.
2. **Trusting gateway-set identity headers.** `X-User-Id` from the gateway is forgeable by anyone reaching a service directly. Pass the token; services verify it themselves.
3. **HS256 secrets in three programs.** Whoever can check can mint. ES256: gateway and notifications hold only public keys.
4. **Business rules at the edge.** They escape the owning service's tests. Routing and edge jobs only.
5. **Timeouts on endless streams.** The kitchen SSE through a 10-second proxy timeout dies every 10 seconds. Long-lived paths get no timeout, deliberately.

## Check your understanding
<!-- bite: a31fa59e-144d-4caf-a195-8e99a2606368 -->

Try each one before you open the answer.

1. <!-- q: open id="e2154265" -->
   A client sends `X-Mama-Put-Service: notifications` and `X-Forwarded-For: 1.2.3.4` to the gateway. What happens to each, and why?

   <details><summary>Answer</summary>

   Both are deleted before proxying. `x-mama-put-*` is the internal namespace — letting clients set it is spoofing; `x-forwarded-*` is rebuilt by the proxy itself, so client-supplied values are discarded (`client_ip` in Security 2 then counts hops from the gateway's own additions).

   </details>

2. <!-- q: mcq id="792a9432" -->
   Why must the gateway stream bodies instead of reading them whole?

   - [x] Buffered-then-resent bodies change bytes (voiding raw-body HMAC checks) and hold whole uploads in gateway memory
   - [ ] Starlette forbids `await request.body()` in gateways
   - [ ] Streaming is always faster
   - [ ] httpx can't send buffered bodies

   <details><summary>Answer</summary>

   Paystack's webhook and provider receipts are verified over exact raw bytes (Payments and Webhooks 2); any parse/reserialise in between breaks signatures. Streaming also means a large upload never sits whole in the gateway.

   </details>

3. <!-- q: exact id="f9f11d09" answer="15" -->
   During the HS256→ES256 switch, after the API starts signing ES256, how many minutes must pass before HS256 checking can be removed? (One access-token lifetime.)

   <details><summary>Answer</summary>

   15 minutes — one access-token lifetime, after which every HS256 token has expired. Refresh tokens are opaque strings in the database and don't change.

   </details>

4. <!-- q: open id="d3ced37a" -->
   The gateway verifies Ada's token, then notifications verifies it again. Why check twice instead of trusting the gateway's `X-User-Id` header?

   <details><summary>Answer</summary>

   The gateway's verdict is only valid for requests that actually passed through it. A header is forgeable by anyone who can reach notifications directly, or through a route a bug left out of the table. Each service keeping its own lock means one table bug can't become an impersonation hole.

   </details>

5. <!-- q: mcq id="b05acecc" -->
   Which of these belongs in the gateway?

   - [x] A coarse per-IP rate limit counted once, shared by all service copies
   - [ ] "No orders after 22:00"
   - [ ] Stitching the API's orders with notifications' preferences into one response
   - [ ] The login-attempt limit

   <details><summary>Answer</summary>

   The per-IP floor (600/15 min) — every service wants it, identically. Order cut-offs are business rules (orders service), stitching is a BFF (its own service), and only the API knows what a failed password is.

   </details>

## Practice
<!-- bite: fa945807-6e7d-4f63-a36f-2867f31eaa86 -->

1. Build the gateway app with the route table and the streaming proxy; point the phone-app base URL at it.
2. Do the ES256 expand switch on the API, turn on gateway login checks only at contract time, and move CORS/global-limit ownership to the gateway.
3. Walk one request of each kind (menu, preferences, a provider receipt with its signature, the kitchen stream for a minute, the chat) through the gateway and watch the request id on both sides.

**Done when** all five walks succeed through one host; a spoofed `X-Mama-Put-Service` header never reaches a service (log it at the edge); the kitchen stream survives past any proxy timeout; a signed receipt still verifies byte-for-byte; and logging in during the switch never drops (old tokens work in expand, new tokens work throughout).

## Before moving on
<!-- bite: b8f69547-614e-4de0-8219-5dcc15f4ef05 -->

One front door now serves the phone, the providers and Funke alike; the edge jobs happen once, logins are checked twice by programs that can't mint them, and both services keep their own locks.

Inside the API, a harder problem has been waiting: delivery orders need a rider booked *before* cooking, across three other systems, with nobody able to roll anything back. That's a saga, and it starts next.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/071-sagas-1|Sagas 1: Booking a Rider, Step by Step]]. Delivery orders, orchestration, a pure state machine, and commands that survive crashes.

## Related
<!-- bite: 9118da44-205c-4e40-9914-df3b121c76e4 -->

- [[backend/frameworks/fastapi/07-more-than-one-service/069-calling-services-safely-3|Previous: Calling Other Services Safely 3]]
- [[backend/12-microservices/08-api-gateways/index|API Gateways]] — the gateway idea in the core, measured
- [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1]] — the headers, CORS and limits the edge now owns once

## About this lesson
<!-- bite: 3aec72d8-c833-4c08-a9a8-b6362ac23d0d -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|API Gateway]] in FastAPI/httpx idiom, and not run. Adaptations pinned: the gateway is a **second FastAPI app** (third uvicorn entry point counting notifications) in the workspace, proxying with a lifespan-built `httpx.AsyncClient` in true streaming mode both directions (`request.stream()` in, `aiter_raw()` out), so raw-body signatures and large uploads survive untouched; the six edge jobs reuse earlier components (request-id middleware shape, Security 2's header set and CORS list, Caching 2's Redis rate limiter, the 2 MB body cap) and the route table is plain data with first-match-wins; login checks at the gateway are ordinary dependencies because the gateway is a FastAPI app, while the API's move from HS256 to ES256 (expand → switch → wait 15 min → contract, verified via PyJWT `PyJWKClient` exactly as in MCP in Production 1) is what lets a checker exist that cannot mint; WebSocket proxying is taught honestly — `httpx` cannot relay upgrades, so the chat is relayed by a two-pump `websockets` bridge — and the kitchen SSE gets no proxy timeout. The gateway is its own app with its own OpenAPI document; the API pin stays 118. Live-check risks: httpx streaming request/response lifecycle (`BackgroundTask` close ordering), header-cleaning completeness (`x-forwarded-*` rebuild), JWKS caching/rotation in `PyJWKClient`, and pump cancellation on abrupt client disconnects.
- **Level:** Advanced. Lesson 70 on the API gateway, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers one front door for both services, a streaming httpx reverse proxy with a plain-data route table, the six edge jobs done once, ES256 login checks that can't mint tokens (expand-and-contract switch), WebSocket relay and stream pass-through, and what never belongs in a gateway.
