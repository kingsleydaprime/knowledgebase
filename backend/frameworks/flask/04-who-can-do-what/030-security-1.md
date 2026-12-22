---
id: 130f7a1d-e2f1-4acc-932f-809ab7247991
---

# Security 1: Headers, CORS and Rate Limits

**Security, for a backend, means making sure the API still behaves correctly when the people calling it are trying to break it: guessing passwords, flooding it with requests, calling it from someone else's website, or sending "files" that are really attacks.**

## Before you start
<!-- bite: 8f186491-6e8e-46a8-9850-71e34338ff78 -->

You should have authentication and authorization from [[backend/frameworks/flask/04-who-can-do-what/029-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Add the security headers every API should send, from Flask's after-request machinery.
2. Explain what CORS is (and isn't), and allow only Mama Put's own websites with Flask-CORS.
3. Rate-limit the whole API and the login route much more strictly — with token buckets that are honest about living in one process, and a client-IP rule whose hop count matches today's topology (zero proxies, until the gateway batch).

## What security means for a backend
<!-- bite: 42e65db8-b7cf-40c0-b39b-679bad910847 -->

Everything so far assumed our own app was the one calling. Out on the internet, people guess passwords, flood servers and call APIs from other websites. So what does a Flask API do to stand up to callers who are trying to break it? Everything so far assumed our own app was the caller. This lesson assumes the internet is.

This is part 1 of 2. Here we add security headers, CORS and rate limits. Part 2 adds size limits and timeouts, safe photo uploads, and the boring habits that matter most.

## Where we stopped
<!-- bite: d581bdea-4992-4d69-a8c8-a3e838de1379 -->

Authorization 2 ended with three attacks we haven't stopped:

1. **Password guessing.** Nothing stops someone trying 10,000 passwords against `ada@example.com`.
2. **Other websites calling our API.** A page on `evil.example` runs JavaScript in Ada's browser. Can it call our API as her?
3. **Uploads.** Mama wants a photo for each dish. A "photo" could be 2 GB, or an HTML page, or a program.

And a few we haven't even mentioned: requests that dribble in one byte a minute to hold connections open, and responses that let a browser guess what kind of content they are.

## Think of it like this
<!-- bite: 91173e6f-f39d-428b-8de8-9c70394531c5 -->

Mama Put's stand is now on a busy road, not in a quiet street. So she does what any sensible seller on a busy road does:

1. She puts up clear **signs**: "No smoking near the pots. Pay before you eat." (Security headers tell browsers the rules.)
2. She only takes **phone orders from numbers she knows**: her own shop's line and her sister's. (CORS.)
3. If one person asks for "just one more taste" fifty times, she stops serving them for a while. (Rate limiting.)
4. When a supplier brings a sack "of rice", she opens it and looks, and she doesn't accept sacks bigger than her store. (Upload checks.)
5. If someone stands at the counter for ten minutes saying nothing, she serves the next person. (Timeouts.)

**Where the picture stops working.** Mama can *see* a troublemaker. A server only sees requests, often thousands a second, and attackers rotate addresses. Each defence makes attacks slower and more expensive; none makes them impossible. That's why there are several, layered.

## Terms used in this lesson
<!-- bite: b26aeb6d-4195-4976-bcae-ed8c03917204 -->

1. **Security header**: This is a response header that tells the browser how to treat our content safely, like "never guess this file's type" or "only ever talk to me over HTTPS".
2. **Origin**: This is a website's scheme, domain and port together, like `https://kitchen.mamaput.example`. Two pages have the same origin only if all three match.
3. **CORS**: This stands for **cross-origin resource sharing**. Browsers stop a page from one origin reading responses from another origin, unless that other server says it's allowed. CORS is how our server says so.
4. **Rate limiting**: This is capping how many requests one caller can make in a time window, and answering **429 Too Many Requests** past the cap. Our buckets refill continuously, so the cap is a rate, not a cliff edge once a window.
5. **Brute force**: This is guessing, again and again, until something works, like trying passwords one after another.
6. **Reverse proxy**: This is a server in front of ours, like a gateway or a cloud load balancer, that receives requests from the internet and passes them on. It changes who our app thinks the caller is — the last section's whole problem.

## Step 1: security headers from an after hook
<!-- bite: 642b7fa7-7ea4-4e4c-8c48-e5ebcb27ce90 -->

No helmet in Flask-land — the after-request machinery from Middleware is the home. In `app/shared/hooks.py`, beside the stamper:

```python
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers.pop("Server", None)
    if request.is_secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if request.path.startswith("/auth/"):
        response.headers["Cache-Control"] = "no-store"
    return response
```

Registered in `create_app()` after `stamp_response` (`app.after_request(security_headers)`) — after hooks run in reverse registration order, so this one touches the response last, after the stamps. Now compare the headers before and after with `curl -sI http://127.0.0.1:5000/v2/menu`:

1. **`X-Content-Type-Options: nosniff`**: "Don't guess what this is; believe my `Content-Type`." Without it, a browser might decide an uploaded "image" is really HTML and run it.
2. **`Strict-Transport-Security`**: "For the next year, only ever talk to me over HTTPS" — set only when the request itself arrived over HTTPS (`request.is_secure`), so plain-HTTP development doesn't teach browsers a rule about a host that isn't listening that way yet.
3. **`X-Frame-Options: DENY`**: "Don't let other sites put me in a frame", which stops tricks where your page is hidden under someone else's button.
4. **`Cache-Control: no-store` on `/auth/`**: token responses must never sit in a shared cache. Scoped to the auth paths deliberately — the menu is public and cacheable.
5. **`Server` removed**: Werkzeug/gunicorn happily announce themselves (`Server: Werkzeug/3.1.9 Python/3.14`). It helped nobody but attackers looking for a framework version with a known bug. (Cosmetic, not a boundary — named as such.)

Deliberately absent: a blanket `Content-Security-Policy`. For a JSON API its value is low, and a strict CSP would blank the Swagger UI at `/apidocs/` (which loads its own scripts). If you add one, scope it — docs route has different needs than API responses. Don't turn a policy off wholesale to make a page render; scope it.

## Step 2: CORS, and what it isn't
<!-- bite: e322b66f-59ef-4adf-a8ae-c6dfdfa36504 -->

First, the most important sentence about CORS: **CORS is not a lock on your API.** It only affects JavaScript running in a **browser**. `curl`, a phone app, Postman and an attacker's script ignore it entirely. Every real protection — authentication, authorization and rate limits — must work without it.

So what *is* it for? Browsers have a rule called the **same-origin policy**: a page from `evil.example` can *send* requests to `api.mamaput.example`, but it can't *read* the responses, unless our server says that origin is allowed. That protects Ada: if she's logged in to a Mama Put website, a random site she visits can't quietly read her orders through her browser.

Mama Put's phone app isn't a browser, so it needs no CORS at all. But the kitchen has a web dashboard at `https://kitchen.mamaput.example`, and that one does. Flask-CORS is the extension the Flask ecosystem uses for exactly this:

```bash
uv add flask-cors
```

```python
import os

from flask_cors import CORS

origins = [
    origin.strip()
    for origin in os.environ.get(
        "ALLOWED_ORIGINS",
        "https://kitchen.mamaput.example,https://mamaput.example",
    ).split(",")
    if origin.strip()
]
CORS(
    app,
    resources={r"/*": {"origins": origins}},
    methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Api-Version", "Idempotency-Key"],
    expose_headers=["X-Request-Id", "Deprecation", "Sunset", "Link"],
    max_age=600,
)
```

1. **`origins`**: an allow-list from the environment. A request with no `Origin` header isn't from a browser page (it's `curl` or the phone app), so CORS doesn't apply and normal checks run. A browser page from an origin not on the list gets no CORS headers, so its JavaScript can't read the answer.
2. **`allow_headers`**: the request headers a browser page may send. `Authorization` is needed for tokens, and `Idempotency-Key` for [[backend/frameworks/flask/04-who-can-do-what/032-idempotency-1|Idempotency 1]].
3. **`expose_headers`**: by default, browser code can only read a few response headers. We let the dashboard read the request ID and the deprecation headers.
4. **`max_age=600`**: before a "non-simple" request (one with `Authorization`, say), the browser sends an `OPTIONS` **preflight** asking "may I?". `max_age` lets it remember the answer for 10 minutes instead of asking every time.

Never use `origins="*"` together with credentials. Ours uses bearer tokens, not cookies, so `supports_credentials` stays off — with tokens in headers, a wildcard would still be wrong here: it tells every website on earth that browser pages may read this API, which is the opposite of the allow-list above. Move the origin list to config in [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], since staging and production have different websites.

## Seeing what CORS does
<!-- bite: 3a8e2b69-1b50-44fc-911b-154905355166 -->

Three callers, one API. Only the browser pages are affected.

![What CORS does and does not do: a page on evil.example can send a request in Ada browser but the browser hides the answer unless our server lists that origin; a page on kitchen.mamaput.example is listed and can read it; the phone app and curl never ask about CORS, so only authentication decides for them](../../../images/fl-cors.svg)

## Step 3: rate limiting, Flask-shaped
<!-- bite: bab83838-ec25-4d9f-bd43-f16f29a54f15 -->

Two limits, for two different dangers — and in Flask both are token buckets in `app/shared/rate_limits.py`, because that is the honest sync shape: a dict of buckets guarded by a `threading.Lock` (Flask views run on worker threads that share this process), refilling continuously:

```python
import threading
import time


class TokenBucket:
    def __init__(self, capacity: float, refill_per_second: float):
        self._capacity = capacity
        self._refill = refill_per_second
        self._tokens = capacity
        self._updated = time.monotonic()
        self._lock = threading.Lock()

    def _refilled(self, now: float) -> float:
        elapsed = now - self._updated
        return min(self._capacity, self._tokens + elapsed * self._refill)

    def take(self, now: float | None = None) -> tuple[bool, int, float]:
        now = time.monotonic() if now is None else now
        with self._lock:
            self._tokens = self._refilled(now)
            self._updated = now
            if self._tokens >= 1:
                self._tokens -= 1
                return True, int(self._tokens), 0.0
            retry_after = (1 - self._tokens) / self._refill
            return False, 0, retry_after

    def peek(self, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        with self._lock:
            return self._refilled(now) >= 1
```

**A general limit for everything**, so one caller can't flood the API. It runs as a before-request hook (returns the 429 problem itself, short-circuiting like Middleware's guard):

```python
def create_general_limit(hops: int = 0, capacity: int = 600, window_seconds: int = 900):
    buckets: dict[str, TokenBucket] = {}
    refill = capacity / window_seconds

    def general_limit():
        ip = client_ip(request, hops)
        bucket = buckets.get(ip)
        if bucket is None:
            bucket = buckets[ip] = TokenBucket(capacity, refill)
        allowed, remaining, retry_after = bucket.take()
        if not allowed:
            response = problem(
                429, "too-many-requests", "Too many requests",
                "You're sending requests too quickly. Wait a little and try again.",
            )
            response.headers["Retry-After"] = str(int(retry_after) + 1)
            return response
        g.rate_limit_remaining = remaining

    return general_limit
```

(The `RateLimit-Limit`/`RateLimit-Remaining`/`RateLimit-Reset` headers ride along via the same problem response pattern — the stamper adds the remaining count from `g` when present. Well-behaved clients slow down by themselves when they can see the budget.)

**A strict guard for logging in**, so password guessing becomes hopeless. This one cannot be a pure before hook, and the reason is worth stating: a before hook runs *before* the outcome is known, so it cannot tell a failed login from a successful one. So the guard is split — **check** before verifying (peek, spend nothing), **record** after a failure (spend one token), in the login view itself:

```python
class LoginGuard:
    def __init__(self, capacity: int = 5, window_seconds: int = 900):
        self._capacity = capacity
        self._refill = capacity / window_seconds
        self._buckets: dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def _bucket(self, email: str) -> TokenBucket:
        key = email.lower()
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = self._buckets[key] = TokenBucket(self._capacity, self._refill)
            return bucket

    def check(self, email: str) -> bool:
        return self._bucket(email).peek()

    def record_failure(self, email: str) -> None:
        self._bucket(email).take()
```

```python
    @auth_bp.post("/login")
    def login():
        body = parse_body(Login)
        if not login_guard.check(body.email):
            return problem(429, "too-many-requests", "Too many requests",
                           "Too many failed logins. Wait a little and try again.")
        try:
            return ok(auth_service.login(body.email, body.password))
        except AppError as err:
            if err.code == "wrong-email-or-password":
                login_guard.record_failure(body.email)
            raise
```

Five failed logins per 15 minutes (refilling continuously) means an attacker gets about 480 guesses a day per account, not millions. Against a 10-character password, that's nothing. A successful login spends nothing, so Ada isn't locked out by her own good logins — the FastAPI sibling's `skipSuccessfulRequests` honesty, kept: only *failures* are recorded, because only failures are the attack.

These limits count per **client IP** for the general bucket, and per **email** for the login guard. Two things about that:

1. **Behind a reverse proxy, every request seems to come from the proxy.** Then *everyone* shares one general bucket, and one busy minute locks out all customers. The proxy puts the real address in the `X-Forwarded-For` header, and our `client_ip` walks it by a configured hop count:

   ```python
   def client_ip(request, hops: int) -> str:
       peer = request.remote_addr or "unknown"
       if hops <= 0:
           return peer
       forwarded = request.headers.get("X-Forwarded-For", "")
       parts = [part.strip() for part in forwarded.split(",") if part.strip()]
       return parts[-hops] if len(parts) >= hops else peer
   ```

   **At this stage of the course the honest value is `BEHIND_PROXY_HOPS=0`** — requests reach Flask directly (dev server, or gunicorn in production), there is no proxy in front yet, so the peer *is* the client and any `X-Forwarded-For` a client sends is ignored, exactly as it should be. When the gateway lands (Part 6, Api Gateway), the hop count becomes the real number of proxies in front — 1 for a single gateway — set from the environment in `create_app()`. Set it higher than reality today and an attacker can send their own `X-Forwarded-For` with a fake address, giving them a fresh bucket on every request.

2. **The buckets live in this process's memory.** Run four gunicorn workers and each counts separately (the real limit is up to four times the nominal one, per worker); restart and the counts reset. In [[backend/frameworks/flask/05-what-real-products-need/045-caching-2|Caching with Redis 2]], with Redis running, these limiters get a shared store. Until then, the numbers above are per-process truths, stated so nobody mistakes them for fleet-wide guarantees.

For login, attackers spread guesses across many addresses, so the per-email bucket is the load-bearing one: one account gets 5 failures per window no matter how many addresses the guesses come from, plus whatever their own IP bucket allows.

## Seeing the two limits
<!-- bite: 9fe51575-f831-40ef-883b-3ac0d68d5828 -->

The two limits from this step, with the numbers Mama Put uses — and where the client address comes from.

![Two token buckets: everything shares 600 tokens per client IP refilling 600 per 900 seconds (about 40 a minute); login failures spend from a per-email bucket of 5 refilling over 900 seconds, so the sixth wrong password inside the window gets 429 too-many-requests with RateLimit headers; client IP with hops 0 is the peer address, X-Forwarded-For ignored until a gateway exists](../../../images/fl-login-limit.svg)

## The Python in this lesson
<!-- bite: 7676198e-8a29-4f0c-a5de-ef6b693f4b3c -->

1. **`threading.Lock` around bucket state**: Flask serves requests on multiple threads in one process; refill-and-spend must be atomic or two threads can both spend the last token. One lock per bucket, held for arithmetic only — never across I/O.
2. **`time.monotonic()`**: A clock that only moves forward, immune to wall-clock adjustments. Rate limiting measures *elapsed* time; monotonic is the right clock for it (wall time is for timestamps).
3. **Returning a response from a before hook**: The general limiter answers 429 itself, short-circuiting before routing — Middleware's guard shape, reused. After hooks (stamp, security headers) still run on that response.
4. **`request.is_secure`**: Flask's view of the scheme, honouring `X-Forwarded-Proto` only when proxy headers are trusted by deployment config — another reason HSTS is set conditionally here, not blindly.
5. **`parts[-hops]`**: Negative indexing from the right of `X-Forwarded-For` (`client, proxy1, proxy2`): hops=1 trusts the last entry as the client. The `len(parts) >= hops` guard falls back to the peer rather than indexing into a forged short header.

## Your project so far
<!-- bite: 7d716675-cc18-4df6-a171-83e4c3ef5beb -->

```text
mama-put/
├── pyproject.toml                  ← now also depends on flask-cors
├── .env                            ← now also ALLOWED_ORIGINS, BEHIND_PROXY_HOPS=0
└── app/
    ├── main.py                     ← CORS(app, ...); general limiter + security headers registered
    ├── auth/routes.py              ← login spends failure tokens via LoginGuard
    └── shared/
        ├── hooks.py                ← security_headers after hook
        └── rate_limits.py          ← NEW: TokenBucket, create_general_limit, LoginGuard, client_ip
```

## Common mistakes
<!-- bite: d5304225-93fb-4bc7-b22d-e0db28b9751a -->

1. **Thinking CORS protects the API.** It only stops browser pages reading responses. Everything else ignores it.
2. **`origins="*"` with credentials (or casually at all).** Either browsers refuse it, or you've let every site in. Allow-list real origins from the environment.
3. **`BEHIND_PROXY_HOPS` set higher than reality** (today: anything above 0). Attackers fake `X-Forwarded-For` and get unlimited fresh buckets. Set the real proxy count — zero, until a gateway exists.
4. **Rate-limiting login like everything else.** Login needs a much stricter, per-account limit than reading the menu — and failures recorded after the fact, because before hooks can't know the outcome.
5. **Forgetting the buckets are per-process.** Four workers, four bucket sets. The shared Redis store is Caching 2's job; until then, say "per process" out loud.

## Check your understanding
<!-- bite: 69844d0c-667d-47b0-9a7d-b2260d52a581 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c1ca0812" -->
   A phone app and `curl` both call `GET /orders` with Ada's token. Does CORS affect either?

   - [x] No; CORS only applies to browser pages
   - [ ] Yes, both are blocked without `Access-Control-Allow-Origin`
   - [ ] Only curl is blocked
   - [ ] Only the phone app is blocked

   <details><summary>Answer</summary>

   CORS only applies to JavaScript in a browser page reading a response from another origin. Neither is a browser page, so only authentication and authorization apply.

   </details>

2. <!-- q: open id="238b2b3f" -->
   Why does the login guard record only failures, and check before verifying?

   <details><summary>Answer</summary>

   A before hook can't know the login outcome, so the honest split is: peek before verifying (spend nothing), record a failure only after `wrong-email-or-password`. Successes spend no tokens, so Ada isn't locked out by her own good logins, while an attacker guessing wrong burns the per-email bucket fast.

   </details>

3. <!-- q: open id="2dde6bad" -->
   You deploy behind a load balancer (one proxy) and leave `BEHIND_PROXY_HOPS=0`. What do customers notice at lunchtime?

   <details><summary>Answer</summary>

   Every request seems to come from the load balancer's address (the peer), because `client_ip` ignores `X-Forwarded-For` at hops=0. All customers share one general bucket, and at lunchtime everyone starts getting 429s together. Set hops to 1 when the proxy actually lands.

   </details>

4. <!-- q: exact id="4cff5344" answer="40" -->
   The general bucket refills 600 tokens per 900 seconds. On average, how many requests a minute is that?

   <details><summary>Answer</summary>

   600 / 15 = 40.

   </details>

5. <!-- q: exact id="1525b6d8" answer="20" -->
   The login bucket holds 5 failures, refilling 5 per 900 seconds. An attacker tries passwords non-stop for one hour against one account. At most how many guesses do they get?

   <details><summary>Answer</summary>

   5 immediately + 5 per 900-second refill × 4 windows ≈ 20 guesses in the hour (continuous refill smooths the edges). A list of 10,000 likely passwords would take over 20 days.

   </details>

6. <!-- q: open id="fa8db8cb" -->
   Why is the login guard keyed by email rather than only by IP?

   <details><summary>Answer</summary>

   Attackers spread guesses across many addresses, so a per-IP limit alone gives each address a fresh allowance against the same account. The per-email bucket caps guesses *per account* (5 per window) no matter where they originate; the per-IP general bucket separately caps flooding.

   </details>

## Practice
<!-- bite: ef298c4d-48c4-4d24-ba69-d521cded7225 -->

1. Add a second failure dimension to the guard: also record failures per client IP (10 per hour), so one address spraying many accounts is throttled too.
2. From the browser console on any other website, run `fetch("http://127.0.0.1:5000/menu").then(r => r.json())`.

**Done when** the sixth wrong password in the window gets 429 with `RateLimit`/`Retry-After` headers, the browser console shows a CORS error for the other website, and `curl -sI http://127.0.0.1:5000/menu` shows `nosniff` and no `Server` header.

## Before moving on
<!-- bite: 50aacedf-7e2e-47fc-8afe-cb599fc33558 -->

Browsers get headers that keep them safe, only Mama Put's own websites may read answers in a browser, and guessing passwords is now hopeless — per account, per address, with the hop count honestly at zero until a gateway exists.

But nothing limits *how big* or *how slow* a request can be, and Mama wants dish photos, which means accepting files from strangers.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/031-security-2|Security 2: Limits, Uploads and the Boring Things]]. Size limits and timeouts, photo uploads checked by their real bytes, and the everyday habits that stop most attacks.

## Related
<!-- bite: 20f73d44-0288-4a1e-9182-f9526dfd397e -->

- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]]: the ideas in any framework
- [[backend/frameworks/flask/04-who-can-do-what/029-authorization-2|Previous: Authorization 2]]

## About this lesson
<!-- bite: 59f9b463-af08-4ee1-8d79-7a218a0f3eaf -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]] in Flask idiom (after-hook security headers, Flask-CORS, hand-rolled token buckets with check-then-record login guard), and not run as a whole. Verified in scratch while writing: `client_ip` hop arithmetic (0 = peer, forged headers ignored), bucket burst/refill numbers (600/900 ≈ 40/min; 5-failure login bucket ≈ 20 guesses/hour), and Flask-CORS preflight handling. Live risks on this batch's list: exact `RateLimit` header spellings from the stamper, CORS preflight against the versioned mounts, and limiter behaviour across threaded workers. Scratch Postgres ran on `postgres:16-alpine`; lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 30, part 1 of 2 on security, in [[backend/frameworks/flask/index|Flask]]. Covers security headers from an after hook, what CORS is and isn't (same-origin policy, allow-lists, preflights, exposed headers) via Flask-CORS, general and per-email login token-bucket rate limits with check-then-record honesty, and client-IP trust at `BEHIND_PROXY_HOPS=0` until the gateway batch.
