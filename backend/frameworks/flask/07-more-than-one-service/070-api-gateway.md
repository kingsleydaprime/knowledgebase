---
id: 4d1f39c4-e16f-4644-aeef-fad56d499ccb
---

# API Gateway: One Front Door

**An API gateway is one server that sits in front of all your services and is the only one the outside world talks to.**

## Before you start
<!-- bite: 269af14a-93c1-4968-892b-d7f91756fa0e -->

You should have both services and the service tokens from [[backend/frameworks/flask/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]], and the notification platform's admin and receipt routes from [[backend/frameworks/flask/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]].

The idea is taught in the core's [[backend/12-microservices/08-api-gateways/index|API Gateways]]; this lesson builds Mama Put's.

After this lesson you will be able to:

1. Put one gateway in front of both services, routing by path — as its own Flask factory app.
2. Do the jobs every request needs once, at the edge: request ids, clean headers, CORS, size limits and a coarse rate limit.
3. Check logins at the gateway without letting it make logins, by moving user tokens to a key pair.
4. Pass the kitchen stream through, and say honestly what a WSGI gateway cannot do (WebSocket upgrades).

## What an API gateway is
<!-- bite: fe663527-053c-4e78-b52f-8a07fc28ee8a -->

Ada's phone talks to the API. But her notification settings now live in the notifications service, Funke's template page is there too, and the SMS provider has to reach it with delivery receipts. Should the phone know about two servers, each with its own CORS, rate limits and login checks? Or should there be one front door? **An API gateway sends each request to the right service, and does the jobs every request needs (ids, headers, CORS, limits, a first login check) in one place, so no service can forget them.** It's a reverse proxy with opinions. It doesn't decide anything about orders or messages; the services behind it still do all of that.

## Where we stopped
<!-- bite: 67955eb8-c0eb-4dae-aae3-c317ce9cf505 -->

Count Mama Put's front doors after the notification platform:

1. **The API**: REST v1 and v2, GraphQL, MCP, short links, the kitchen stream, the rider chat.
2. **Notifications**, which now has routes outsiders need:
   1. `GET` and `PUT /preferences`: Ada choosing WhatsApp before SMS, and turning marketing on or off. Notifications owns preferences, so the route lives there.
   2. `POST /providers/<channel>/receipts`: delivery receipts from the SMS, WhatsApp and email providers.
   3. `/admin/templates` and `/admin/deliveries`: Funke's pages, which Splitting Out 4 left "internal network only, for now".

Two doors means the phone app knows two hosts, CORS is set up twice, rate limits are counted twice, and every security habit from [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]] and [[backend/frameworks/flask/04-who-can-do-what/031-security-2|Security 2]] has to be remembered twice. Worse, notifications was written as an internal service. It has never had security headers, a login check, or a rate limit.

## Think of it like this
<!-- bite: 7ec6b327-f08e-44e1-8512-e994f877cf26 -->

A Lagos estate has one gate, and a gateman. Every visitor comes through it, whichever house they want.

The gateman asks where you're going and points you to the right street. He writes your name in the book. He doesn't let you bring in a lorry. If you say you're visiting the Okafors, he may ask to see that you're expected. But he doesn't let you **into** the Okafors' house: they still open their own door, and they still check who you are.

**Where the picture stops working.** A gateman who's bribed lets in anyone. Our gateway is a program we wrote: its danger isn't bribery but bugs and too much power. So it gets exactly the power it needs (it can check a login, but not create one), and every house keeps its own lock.

## Terms used in this lesson
<!-- bite: 19954f77-7b34-4fa8-81dc-6fe919968ca0 -->

1. **Reverse proxy**: This is a server that receives requests and passes them on to another server, then passes the answer back. The client only ever sees the proxy.
2. **Edge**: This is the outer boundary of a system, where requests from the internet first arrive.
3. **Route table**: This is the gateway's list of which paths go to which service.
4. **Spoofed header**: This is a header a client sets to pretend to be something it isn't, such as `X-Mama-Put-Service: notifications`.
5. **JWKS**: This is a JSON Web Key Set, a public list of the keys that can check a service's tokens, usually served at `/.well-known/jwks.json` — here, JSON Web Key Set spelled out because the gateway's whole login check is built on fetching one.

## Step 1: a gateway service — a third Flask factory
<!-- bite: f516080c-01c0-4b10-9de3-15802a2bc3e8 -->

A new package, `gateway/`, in the same uv project, with its own factory in the shape this subject already uses twice (`create_app`, `create_notifications_app`): `create_gateway_app()` in `gateway/app.py`, run as its own program beside the other two (`gunicorn 'gateway.app:create_gateway_app()'`, port 8080). It is deliberately **not** a blueprint on the API and not a mount inside any existing app — a gateway that lives inside a service it fronts is a gateway that shares that service's fate, its deploys and its thread budget.

Why build it in Flask instead of using Kong or Envoy? Because this subject is Flask, and a small gateway you wrote yourself shows every job a gateway does. Step 6 says when to buy one instead — and for the WebSocket case in Step 4, "buy (or borrow) a non-WSGI proxy" stops being advice and becomes the honest composition.

The route table, `gateway/routes.py`, is plain data:

```python
ROUTES = [
    # prefix, target, strip prefix?, login level, replacement prefix or None
    ("/notifications", "notifications", True, "user", None),
    ("/admin/notifications", "notifications", True, "staff", "/admin"),
    ("/providers", "notifications", False, "none", None),
    ("/", "api", False, "none", None),      # the API checks its own routes
]
```

Order matters, and **here is a pinned disagreement with the Express sibling**: Express matches these prefixes first-match-wins because that is what its router does. Werkzeug does no such thing — it ranks rules by specificity (Routing, [[backend/frameworks/flask/02-the-core-backend/003-routing|lesson 003]]: static beats `<int:…>` beats string, in any registration order), which is not prefix-table semantics at all. So the gateway registers **one** catch-all view and checks the table itself, in order, with a plain loop. First match wins because the loop says so, and the catch-all `/` row is last for the same reason. There is no route to anything internal either way: the API's gRPC port, its metrics and notifications' health check aren't in the table under any prefix a client can reach — `/metrics` falls into the catch-all and the API answers 404, because metrics live on its internal port (Step 5).

## Step 1 (continued): proxying, streaming honestly
<!-- bite: a105eb5b-b758-40d9-8713-e70a83458000 -->

The whole gateway is one view plus edge hooks. The streaming shape below is the lesson's verified core, and it carries a Flask trap worth the price of the lesson: **the generator you hand to `Response` runs after the view returns — outside the request context.** Touching `request.method` or `request.stream` inside it raises `RuntimeError: Working outside of request context` (reproduced in scratch while writing). So the view captures everything it needs into locals first, enters the httpx stream itself (so status and headers are known when the `Response` is built), and lets the generator own closing:

```python
# gateway/app.py
from flask import Flask, Response, g, request


def create_gateway_app(api_url: str, notifications_url: str, limits_redis=None) -> Flask:
    app = Flask("gateway")
    client = httpx.Client(timeout=httpx.Timeout(connect=2.0, read=10.0, write=10.0, pool=2.0))
    app.extensions["httpx"] = client
    app.extensions["jwks"] = PyJWKClient(f"{api_url}/.well-known/jwks.json")
    # ... CORS, security headers, rate limit (Step 2)

    @app.get("/health")
    def health():
        return {"ok": True, "service": "gateway"}

    @app.route("/<path:path>", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
    def proxy(path: str):
        route = match_route("/" + path)            # Step 1's table, first match wins
        require_login(route.level)                 # Step 3; raises problem(401/403)
        method = request.method                    # captured NOW (see the trap above)
        url = TARGETS[route.target] + route.new_path
        if request.query_string:
            url += "?" + request.query_string.decode()
        headers = {k: v for k, v in request.headers.items()
                   if k.lower() not in ("host", "content-length")}
        body = request.stream
        ctx = app.extensions["httpx"].stream(method, url, headers=headers, content=body)
        upstream = ctx.__enter__()

        def generate():
            try:
                yield from upstream.iter_raw()
            finally:
                upstream.close()
                ctx.__exit__(None, None, None)

        drop = ("content-length", "transfer-encoding", "connection")
        out_headers = {k: v for k, v in upstream.headers.items() if k.lower() not in drop}
        return Response(generate(), status=upstream.status_code, headers=out_headers)

    return app
```

Two details in there earn their keep. `/health` still works even though the catch-all exists: Werkzeug ranks the static rule above the `path` converter (003 again), so the gateway's own health check is never proxied — specificity used where it helps, a hand loop where it doesn't. And `content-length` is dropped on the way back because a streamed body has no honest length until it ends; Werkzeug chunks it instead.

One thing the gateway must **not** do is parse bodies. No `request.get_json()` anywhere in the gateway. Paystack's webhook, and the providers' receipts, are checked against the **raw** bytes ([[backend/frameworks/flask/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]]), and a gateway that parsed and re-sent JSON would change them and break every signature. The proxy streams `request.stream` through untouched — bytes Ada's phone sent are the bytes the API verifies.

## Seeing the routes
<!-- bite: 4747e548-7980-4ba8-a0b9-87882b3bef08 -->

Six requests and where each one goes (the diagram script checks the table against these six before drawing).

![The gateway's route table, first match wins: GET /notifications/preferences goes to notifications as /preferences after a user login check; PUT /admin/notifications/templates/receipt/email goes to notifications as /admin/templates/receipt/email after a staff check; POST /providers/sms/receipts goes to notifications unchanged with no login check because the provider signed it; GET /v2/menu and GET /l/4c92 go to the API unchanged; GET /metrics matches the catch-all and the API answers 404 because metrics live on its internal port.](../../../images/fl10-gateway-routes.svg)

## Step 2: the jobs every request needs
<!-- bite: c2a02317-fcbd-4674-906a-41e531cd4e78 -->

The edge work runs as this subject's usual `before_request` / `after_request` hooks on the gateway app (Security 1's shape, moved), in this order:

1. **A request id.** If the request has `X-Request-Id` and it looks like one of ours (a UUID), keep it; otherwise make a new one. Set it on the request going in (`g.request_id`, forwarded in the proxy headers) and on the answer going out. Observability 1 follows this id through every service.
2. **Remove headers clients must never set.** Anything starting `x-mama-put-` is internal; so is `x-forwarded-*`, which the proxy rebuilds itself from the peer. A client that sends `X-Mama-Put-Service: notifications` is trying something, and the header is deleted before the request goes anywhere. (In code this filter runs when the proxy headers are built — Step 1's dict comprehension is where the request-side copy is made.)
3. **Security headers**, once, for every service's answers, with Security 1's settings — an `after_request` hook on the gateway. The API's own copy is removed: two places setting headers is how you get two different answers.
4. **CORS**, once (`flask-cors` on the gateway app), with Security 1's allow-list of Mama Put's own websites.
5. **A coarse rate limit per IP**: 600 requests per 15 minutes, counted on the shared limits Redis with Caching 2's limiter (imported, not rewritten — one project), so three copies of the gateway share one count. It's a floor against floods. The **login** limit stays in the API, because only the API knows what a failed password is. The client IP comes from the peer as seen here — `BEHIND_PROXY_HOPS=0` semantics until Caddy joins in front (Step 5), exactly as Security 1 stated it for this stage.
6. **A body size limit**, by the `Content-Length` header: over 2 MB (the photo upload limit from Security 2) gets `413` before a byte is proxied. Bodies with no length are cut off by the services' own `MAX_CONTENT_LENGTH`, which stays.

None of these is a business rule. That's the test for whether something belongs here: would every service want it, the same way?

## Step 3: a login check that can't make logins
<!-- bite: a76d4cb4-b37c-4fcc-9898-de829c0a7d42 -->

`require_login("user")` on `/notifications` means: no valid customer token, no entry. The gateway can't wave through a request the service would refuse anyway; it just refuses it earlier, before notifications has to think about it.

There's a problem. Authentication 2 signs access tokens with **one secret** (HS256). Anyone who can **check** a token with that secret can also **make** one. Giving the secret to the gateway and to notifications would mean three programs that can mint a staff token, and a bug in any of them leaks the power to log in as anyone.

So user tokens move to a **key pair**, like Calling Safely 3's service tokens: the API signs with an ES256 private key that only it has, and publishes the public half at `GET /.well-known/jwks.json`:

```python
# app/auth/jwks_routes.py (on the API, mounted once)
from cryptography.hazmat.primitives import serialization
from jwt.algorithms import ECAlgorithm


@app.get("/.well-known/jwks.json")
def jwks():
    public_key = serialization.load_pem_public_key(API_PUBLIC_KEY_PEM)
    jwk = ECAlgorithm.to_jwk(public_key)
    jwk.update({"kid": "api-1", "alg": "ES256", "use": "sig"})
    response = jsonify({"keys": [jwk]})
    response.headers["Cache-Control"] = "public, max-age=300"
    return response
```

That route is deliberately **undocumented in flasgger** (the Paystack webhook and GraphQL precedents: pin-free by stated choice, guarded by tests and the url_map), so the contract pin stays **57** through this lesson. The gateway fetches it with PyJWT's `PyJWKClient` (built once in the factory, keys cached by the client) and checks — never signs:

```python
def require_login(level: str) -> None:
    if level == "none":
        return
    header = request.headers.get("Authorization", "")
    token = header[7:] if header.startswith("Bearer ") else ""
    if not token:
        abort(problem(401, "login-required"))
    try:
        claims = jwt.decode(
            token, app.extensions["jwks"].get_signing_key_from_jwt(token).key,
            algorithms=["ES256"], issuer="mama-put-api", audience="mama-put-app")
    except jwt.PyJWTError:
        abort(problem(401, "login-required"))
    if level == "staff" and claims.get("role") not in ("staff", "admin"):
        abort(problem(403, "staff-only"))
```

**The gateway passes the token on, untouched, and adds nothing.** Notifications checks the same token again, against the same published key, and reads the customer's id from it. Why check twice? Because if the gateway trusted itself and sent `X-User-Id: 7` instead, any route a bug left out of the table, or anyone who reached a service directly on the internal network, could claim to be anyone. Every service keeps its own lock. (One honest asymmetry, stated: the gateway reads the `role` *claim*, which can be up to 15 minutes stale — a demoted staff member passes the gate and is then refused by the API's per-request DB role read from Authentication 3. The gate is an early screen, not the lock.)

## Step 3 (continued): switching algorithms without logging everyone out
<!-- bite: 86fff5c3-1a72-42cb-bfe7-dc2001991ad8 -->

Changing how tokens are signed is a live change: phones are holding HS256 tokens right now. The safe order, the expand-and-contract habit:

1. **Expand.** The API **checks** both: ES256 with the new public key, or HS256 with the old secret. It still **signs** HS256. Deploy.
2. **Switch.** The API signs ES256. New logins and refreshes get the new kind. Deploy.
3. **Wait** one access-token lifetime, 15 minutes, so every HS256 token has expired. (Refresh tokens aren't JWTs, Authentication 2; they're random strings in the database, so they don't change.)
4. **Contract.** Remove HS256 checking and delete the secret. Only now turn on the gateway's `require_login`, which only knows ES256.

Do step 4 too early and phones with old tokens are refused until they refresh; do it in this order and nobody notices.

## Seeing a request through the gateway
<!-- bite: ec5d944f-f081-447b-8791-4e5883038b33 -->

Ada saves her preferences, and what happens on the way.

![PUT /notifications/preferences from Ada's phone carrying a spoofed X-Mama-Put-Service header: the gateway gives it a request id, deletes the spoofed header, applies security headers, CORS, the per-IP limit and the 2 MB size check, verifies her ES256 token with the API's published public key, strips /notifications and proxies PUT /preferences with her token unchanged and the body streamed byte for byte; notifications verifies the same token again and reads her customer id from it; the answer comes back with the request id.](../../../images/fl10-gateway-request.svg)

## Step 4: streams through, WebSockets honestly not
<!-- bite: 8bf4a4c8-52a2-4a18-a24f-770295a5ab71 -->

Two kinds of long-lived request live on the API, and in this runtime they split:

**The kitchen stream (Real-time Updates 1)** is one long answer that never ends, and it *does* pass through: it is an ordinary streaming response. The proxy's generator yields `upstream.iter_raw()` chunks as they arrive — the `: ping` heartbeats included — provided two settings hold: this route's httpx timeout has `read=None` (no read timeout on a stream that legitimately never finishes; connect and pool still bounded), and nothing in the gateway buffers the response. Add a table row for a stream path with that timeout override; the byte path is otherwise identical to Step 1's.

**The rider chat (WebSockets 1) does not pass through this gateway, and the lesson says so plainly.** A WebSocket upgrade is not an HTTP request a proxy can stream: the connection has to become a raw socket pair, and WSGI — the protocol every Flask app here speaks — has no upgrade hook to hand that socket out. httpx has no upgrade support either. The Express sibling forwards the upgrade event; the FastAPI sibling pumps two socket pairs through its ASGI app. Neither shape exists in WSGI. So today the chat keeps its direct route to the API (its ticket and Origin checks from WebSockets 1 still guard it), and the gateway's table simply has no row for it. The recorded upgrade path, written in `DECISIONS.md`: put a non-WSGI proxy (Caddy or NGINX, Step 6) in front when the chat must come through the same door — at which point the Flask gateway shrinks to the edge jobs behind it, or retires. Pretending the upgrade works through Step 1's code would be the one dishonest option.

## Step 5: what changes behind it
<!-- bite: cec41cf7-c1de-4ffd-9613-1cbfa3217ff1 -->

1. **Only the gateway is published.** The API and notifications stop listening on the outside network; in Compose (Production Config and Docker 3) their `ports` go away and the gateway's `8080` is the one door. CI and Deployment 2's Caddy then sends HTTPS traffic to the gateway, not to the API.
2. **`BEHIND_PROXY_HOPS`** in the API becomes the number of proxies in front of it: 1 (the gateway) in development, 2 (Caddy, then the gateway) in production. Get it wrong and Security 1's rate limits count the gateway's IP instead of the customer's.
3. **The API's CORS and global rate limit are removed.** Its login limit stays.
4. **The phone app and websites use one host** (`api.mamaput.example`, the gateway) for everything — except the chat socket, per Step 4's pinned exception.
5. **Notifications** gets Security 1 and 2's habits where they still apply inside it: headers and CORS are now the gateway's job, but its own body size limits and its own token check stay.

## Step 6: what never goes in a gateway
<!-- bite: 99f8eccc-6099-4bb1-865e-0fd08575d3bf -->

The gateway is the one program every request passes through, so whatever is in it is in everyone's way. Keep out:

1. **Business rules.** "Customers can't order after 22:00" belongs in the orders service. A rule in the gateway is a rule the service's own tests never see.
2. **Joining data from several services.** A route that calls the API and notifications and stitches the answers together is a **backend for frontend** (BFF), a service of its own with its own owner. Put it behind the gateway if you need one, not inside it.
3. **Being the only lock.** Covered in Step 3: services check logins themselves.
4. **Anything slow.** Every millisecond here is added to every request — and in this runtime, every slow call is also a parked gateway thread.

**Build or buy?** For a real system, an off-the-shelf gateway usually wins: Caddy or NGINX for routing and TLS, Envoy or Kong for richer rules, or the cloud's own (AWS API Gateway, Azure API Management). They're faster, better tested, and configured instead of programmed — and, per Step 4, a non-WSGI front door is also the only honest way to proxy the chat upgrade. Mama Put's gateway is small enough to read in one sitting, which is why it's Flask here; if it grows past routing and the six edge jobs, that's the sign to replace it.

## The Python in this lesson
<!-- bite: 962fdc2f-74d1-4eff-a185-b3c904a54cdf -->

1. **`@app.route("/<path:path>", ...)` plus a hand loop over `ROUTES`**: one registered rule, ordered matching done in code. Werkzeug's specificity ranking (static > `int` > string > `path`) is not prefix-table semantics, so the table's order is enforced by the loop, not inherited from the router — while a *static* `/health` rule still wins over the catch-all by that same ranking, for free.
2. **Capturing `request.method` / `request.stream` before building the `Response`**: the generator runs outside the request context. Everything the proxy needs is a local by the time `generate()` exists; the context proxies are never touched inside it (verified: touching them raises `RuntimeError`).
3. **`ctx.__enter__()` in the view, `__exit__` in the generator's `finally`**: entering the httpx stream in the view makes `status_code` and headers known at `Response` construction; the generator's `finally` guarantees the upstream socket closes on completion *and* on client disconnect.
4. **`ECAlgorithm.to_jwk(public_key)`**: PyJWT builds the JWK dict (curve point `x`/`y`, base64url) from a `cryptography` public key; the route only adds the `kid`/`alg`/`use` fields and serves it. The gateway's side is `PyJWKClient.get_signing_key_from_jwt(token).key` — check-only by construction: that object has no signing method to abuse.

## Your project so far
<!-- bite: a72b0331-80a0-4261-bd16-62f4657a044b -->

```text
mama-put/
├── gateway/                          ← NEW package: the one front door, :8080
│   ├── app.py                        ← create_gateway_app: edge hooks + catch-all proxy view
│   ├── routes.py                     ← NEW: the route table, first match wins (checked by hand)
│   └── login.py                      ← require_login with the API's published keys (JWKS)
├── app/
│   ├── auth/tokens.py                  ← ES256 signing; HS256 checked only during the switch
│   ├── auth/jwks_routes.py             ← NEW: GET /.well-known/jwks.json (undocumented; pin stays 57)
│   └── main.py                         ← CORS + global limit removed; BEHIND_PROXY_HOPS = hops
└── notifications/
    ├── auth.py                         ← NEW: checks customer and staff tokens with the same JWKS
    └── preferences_routes.py           ← NEW: GET and PUT /preferences, for the logged-in customer
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ae3ebcda-c2ec-4297-b3d2-4633fdd56e65 -->

1. **Parsing bodies in the gateway.** Re-sent JSON breaks every webhook signature. Stream bodies through.
2. **Reading `request` inside the response generator.** It runs outside the request context and raises. Capture into locals in the view.
3. **Passing the user as a header.** `X-User-Id` from the gateway means anything that reaches a service can claim to be anyone. Pass the token and let each service check it.
4. **Sharing the signing secret.** A program that can check an HS256 token can make one. Use a key pair.
5. **A catch-all route that reaches internal paths.** List what's public; anything internal stays on a port the gateway never routes to.
6. **The wrong proxy-hop count.** Every customer looks like the gateway's IP, and one per-IP limit blocks everyone.

## Limits and tradeoffs
<!-- bite: eda3df91-cf69-4e12-b649-92b77d6ff380 -->

1. **The gateway is a thread consumer.** Every proxied request parks a gateway thread for its upstream's whole life — a slow API slows the front door, counted in threads (Calling Safely 1's arithmetic, at the edge). The read timeout and the per-IP limit bound the damage; capacity is workers × threads, stated not hidden.
2. **WebSockets do not come through (Step 4).** The one-host promise has one documented exception until a non-WSGI proxy takes the front. A gateway that claims otherwise in WSGI is lying.
3. **The login check reads a possibly-stale role claim.** Up to one token lifetime (15 minutes) of demotion lag at the gate; the service's per-request DB read remains the real lock. The gate saves work; it does not grant trust.

## Check your understanding
<!-- bite: 425124e1-99a2-41c0-9e3e-246d48886e03 -->

Try each one before you open the answer.

1. <!-- q: mcq id="875be759" -->
   The route table is: `/notifications` (strip, user), `/admin/notifications` (strip to `/admin`, staff), `/providers` (keep, none), `/` (keep, none), first match wins. Where does `PUT /admin/notifications/templates/receipt/sms` go?

   - [x] To notifications as `/admin/templates/receipt/sms`, after a staff check
   - [ ] To notifications as `/templates/receipt/sms`, after a user check
   - [ ] To the API as `/admin/notifications/templates/receipt/sms`
   - [ ] Nowhere: 404 at the gateway

   <details><summary>Answer</summary>

   To notifications as `/admin/templates/receipt/sms`, after a staff check. `/notifications` doesn't match (the path starts `/admin`), `/admin/notifications` does, so its prefix is replaced by `/admin` and the staff check runs first. The loop checks rows in order — Werkzeug's specificity ranking is not consulted for this.

   </details>

2. <!-- q: open id="804fe5d4" -->
   A developer suggests the gateway verify the token and then send `X-User-Id` and `X-User-Role` to the services, "so they don't have to check tokens again". Give two ways this goes wrong.

   <details><summary>Answer</summary>

   Anything that reaches a service directly on the internal network, or through a route a bug left out of the gateway's checks, can set those headers and be anyone. And the services now trust the gateway completely, so one gateway bug becomes a login bug in every service. Passing the token unchanged and letting each service verify it keeps every service's own lock.

   </details>

3. <!-- q: mcq id="66d566bb" -->
   Why does the gateway never call `request.get_json()`?

   - [x] Webhook and receipt signatures are checked against the raw bytes, which re-sent JSON would change
   - [ ] It's too slow for a gateway
   - [ ] httpx can't proxy JSON
   - [ ] The services don't accept JSON

   <details><summary>Answer</summary>

   Paystack's webhook and the providers' receipts are signed over the exact bytes sent. Parsing and re-sending can change spacing, and every signature would fail. The proxy streams `request.stream` through untouched.

   </details>

4. <!-- q: open id="daa13545" -->
   List the four steps for moving access tokens from HS256 to ES256 without logging anyone out, and say why the gateway's login check is turned on only at the end.

   <details><summary>Answer</summary>

   Expand: the API checks both, still signs HS256. Switch: the API signs ES256. Wait 15 minutes, one access-token lifetime, so every HS256 token has expired. Contract: stop checking HS256 and delete the secret. The gateway only knows ES256, so turned on earlier it would refuse phones still holding valid HS256 tokens.

   </details>

5. <!-- q: mcq id="70aa6ef2" -->
   In production, Caddy is in front of the gateway, which is in front of the API. What should the API's `BEHIND_PROXY_HOPS` be?

   - [x] 2
   - [ ] 0
   - [ ] 1
   - [ ] Unlimited: trust every `X-Forwarded-For`

   <details><summary>Answer</summary>

   2: two proxies, Caddy and the gateway. With 1, the API would treat Caddy's address as the customer's; trusting every forwarded header would let any client choose its own IP.

   </details>

6. <!-- q: mcq id="89ccbc83" -->
   Which of these belongs in the gateway?

   - [x] Deleting `x-mama-put-*` headers sent by clients
   - [ ] Refusing orders after 22:00
   - [ ] Combining the menu and the customer's preferences into one answer
   - [ ] Counting failed passwords per account

   <details><summary>Answer</summary>

   Deleting spoofed internal headers: every service wants it, the same way. Order hours are a business rule for the orders service; combining answers is a backend-for-frontend's job; failed passwords are only understood by the API, which keeps its own login limit.

   </details>

7. <!-- q: mcq id="397e7806" -->
   The proxy view builds `Response(generate())` where `generate()` reads `request.method`. The first request arrives. What happens?

   - [x] `RuntimeError: Working outside of request context` — the generator runs after the view returns; capture method, URL, headers and body into locals first
   - [ ] It works: generators keep their defining context alive
   - [ ] Flask replays the request context into generators automatically
   - [ ] It works only under the dev server, not gunicorn

   <details><summary>Answer</summary>

   It raises (reproduced in scratch). A response generator executes after the view has returned and the request context has popped, so `request` is unbound inside it. The view captures everything into plain locals and the generator closes over those.

   </details>

8. <!-- q: open id="28a9713f" -->
   Why can the gateway check ES256 logins without being able to mint them — and what broke when tokens were HS256?

   <details><summary>Answer</summary>

   ES256 is a key pair: the API signs with the private key only it holds; the gateway fetches the *public* key from the JWKS document and can only verify. HS256 is one shared secret — checking and minting are the same capability — so under HS256 the gateway would have needed the signing secret, and any bug in it leaked the power to log in as anyone.

   </details>

9. <!-- q: open id="4dfff431" -->
   Ada's rider chat works directly against the API but not through the gateway on :8080. A teammate calls it a bug. What does the lesson say, and what is the recorded fix?

   <details><summary>Answer</summary>

   It's a stated limitation, not a bug: a WebSocket upgrade needs the raw socket, WSGI has no upgrade hook to hand it out, and httpx can't proxy upgrades — unlike the siblings' Express upgrade event and FastAPI socket pumps. The recorded fix is a non-WSGI front proxy (Caddy or NGINX) for the chat when it must share the door, written in `DECISIONS.md`.

   </details>

10. <!-- q: mcq id="a2e670aa" -->
    The gateway is published on :8080 and its table's last row is `/` → api. A client asks for `GET /metrics`. What answers, and why is that safe?

    - [x] The API, via the catch-all — and it answers 404 there, because metrics are served on the API's internal port, which the gateway never routes to
    - [ ] The gateway itself, from its own metrics route
    - [ ] Nothing: the gateway 404s unknown prefixes before the table
    - [ ] The API's internal metrics port, proxied by the catch-all

    <details><summary>Answer</summary>

    The API answers 404. The catch-all row sends the *path* to the API's public port; the metrics endpoint lives on a different, internal binding the gateway has no route to. Listing only public prefixes is what keeps internals internal.

    </details>

## Practice
<!-- bite: 7defe335-9185-4167-9fc2-22b34cdebfda -->

1. Make the `gateway/` package with the route table, the streaming proxy and the edge hooks.
2. Add `GET /.well-known/jwks.json` to the API, and do the HS256 to ES256 switch in its four steps.
3. Add `require_login`, and the same token check inside notifications for `/preferences` and `/admin`.
4. Pass the kitchen stream through with its no-read-timeout row, move CORS and the global limit out of the API, and write the WebSocket exception into `DECISIONS.md`.

**Done when** the phone app works with one base URL, the gateway's; `curl -H "X-Mama-Put-Service: notifications"` arrives at the service without that header; a Paystack test webhook through the gateway still passes its signature check; `/preferences` with no token is refused at the gateway, and with a token sent straight to notifications is still checked there; and the kitchen stream works through `:8080` (the chat, per Step 4, is the documented exception).

## Before moving on
<!-- bite: 4013e1cf-3931-4a35-9831-4fdfbb475756 -->

Mama Put has one front door. Every request gets an id, clean headers, one CORS policy and a floor of rate limiting; logins are checked early by a gateway that can't make them; and every service still checks for itself.

Behind that door, one flow still crosses too many places to be one transaction. Mama Put starts delivering: after Ada pays, a rider must be booked with Okada Riders, and if none can be found, the plates must be freed, the money refunded and Ada told. That's Postgres, Okada Riders' API, Paystack and the notifications service. No single transaction covers all four.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/071-sagas-1|Sagas 1: Booking a Rider, Step by Step]]. What a saga is, choreography or orchestration, and a saga that books a rider.

## Related
<!-- bite: cd8dec37-beca-4277-9139-0161d1e39a8a -->

- [[backend/12-microservices/08-api-gateways/index|API Gateways]] — the idea, from the start
- [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]] — the CORS, headers and rate-limit settings the gateway now owns
- [[backend/frameworks/flask/07-more-than-one-service/069-calling-services-safely-3|Previous: Calling Other Services Safely 3]]

## About this lesson
<!-- bite: 65f9bc27-50dc-4a56-b1b0-ae30fa447655 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|API Gateway]] in Flask idiom (a **third Flask factory app**, `create_gateway_app()`, run as its own gunicorn program — never a blueprint inside a service it fronts; first-match semantics enforced by a hand loop over plain-data route rows because Werkzeug's specificity ranking is not prefix order, pinned against the Express router, while a static `/health` rule still beats the catch-all by that same ranking; sync httpx streaming with the stream entered in the view and closed in the generator's `finally` — the request-context trap (generator runs outside the context; capture locals first) reproduced and fixed in scratch, then the whole proxy shape verified end-to-end against a mock upstream through `test_client`; **WebSockets honestly do not come through**: WSGI has no upgrade hook and httpx cannot proxy upgrades, pinned against both siblings with the Caddy/NGINX upgrade path recorded in `DECISIONS.md`; JWKS served via `ECAlgorithm.to_jwk` (verified) and checked with `PyJWKClient`, the HS256→ES256 switch in four steps with the gateway check enabled last), and not run as a whole. Verified in scratch while writing: the streaming-proxy pattern (status/headers known at `Response` build, body byte-identical upstream, generator exhausted cleanly), the request-context `RuntimeError` and its fix, and the six route-table cases (asserted in the diagram script). The live two-service walk through a real gateway process, the kitchen-stream read-timeout row, and the webhook-through-gateway signature check are queued in LIVE-RUNS. JWKS route undocumented in flasgger by stated choice; pin stays 57.
- **Level:** Advanced. Lesson 70, the API gateway, in [[backend/frameworks/flask/index|Flask]]. Covers a gateway service as its own Flask factory with a hand-checked first-match route table, sync httpx streaming that never parses bodies, the edge jobs (request ids, deleting spoofed headers, security headers, CORS, a per-IP limit on the shared Redis, a size check), a login check with the API's public keys after moving access tokens from HS256 to ES256 in four steps, the kitchen stream passed through and the WebSocket upgrade honestly excluded, proxy-hop counting, and what never goes in a gateway.
