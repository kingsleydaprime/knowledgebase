---
id: c3b868d5-5847-44fb-89b6-266686f0644f
---

# Security 1: Headers, CORS and Rate Limits

**Security, for a backend, means making sure the API still behaves correctly when the people calling it are trying to break it: guessing passwords, flooding it with requests, calling it from someone else's website, or sending "files" that are really attacks.**

## Before you start
<!-- bite: d8ddd367-aeb1-41bf-809e-b996d820eaed -->

You should have authentication and authorization from [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Add the security headers every API should send, as one middleware.
2. Explain what CORS is (and isn't), and allow only Mama Put's own websites.
3. Rate-limit the whole API, and login much more strictly, behind a proxy — with the counts living where this lesson says they live.

## What security means for a backend
<!-- bite: 76d5de45-efcc-41e9-8c1d-812932e30fc5 -->

Everything so far assumed our own app was the one calling. Out on the internet, people guess passwords, flood servers and call APIs from other websites. So what does a FastAPI API do to stand up to callers who are trying to break it? Everything so far assumed our own app was the caller. This lesson assumes the internet is.

This is part 1 of 2. Here we add security headers, CORS and rate limits. Part 2 adds size limits and timeouts, safe photo uploads, and the boring habits that matter most.

## Where we stopped
<!-- bite: 6ef69faf-a7a5-4f36-9ab7-f5d6f61e9e90 -->

Authorization 2 ended with three attacks we haven't stopped:

1. **Password guessing.** Nothing stops someone trying 10,000 passwords against `ada@example.com`.
2. **Other websites calling our API.** A page on `evil.example` runs JavaScript in Ada's browser. Can it call our API as her?
3. **Uploads.** Mama wants a photo for each dish. A "photo" could be 2 GB, or an HTML page, or a program.

And a few we haven't even mentioned: requests that dribble in one byte a minute to hold connections open, and responses that let a browser guess what kind of content they are.

## Think of it like this
<!-- bite: 56ed6343-3e7f-40a0-9e41-81cf2ccbeed9 -->

Mama Put's stand is now on a busy road, not in a quiet street. So she does what any sensible seller on a busy road does:

1. She puts up clear **signs**: "No smoking near the pots. Pay before you eat." (Security headers tell browsers the rules.)
2. She only takes **phone orders from numbers she knows**: her own shop's line and her sister's. (CORS.)
3. If one person asks for "just one more taste" fifty times, she stops serving them for a while. (Rate limiting.)
4. When a supplier brings a sack "of rice", she opens it and looks, and she doesn't accept sacks bigger than her store. (Upload checks.)
5. If someone stands at the counter for ten minutes saying nothing, she serves the next person. (Timeouts.)

**Where the picture stops working.** Mama can *see* a troublemaker. A server only sees requests, often thousands a second, and attackers rotate addresses. Each defence makes attacks slower and more expensive; none makes them impossible. That's why there are several, layered.

## Terms used in this lesson
<!-- bite: 6a4c849a-1c62-48fd-8275-62aa8779013e -->

1. **Security header**: This is a response header that tells the browser how to treat our content safely, like "never guess this file's type" or "only ever talk to me over HTTPS".
2. **Origin**: This is a website's scheme, domain and port together, like `https://kitchen.mamaput.example`. Two pages have the same origin only if all three match.
3. **CORS**: This stands for **cross-origin resource sharing**. Browsers stop a page from one origin reading responses from another origin, unless that other server says it's allowed. CORS is how our server says so.
4. **Rate limiting**: This is capping how many requests one caller can make in a time window, and answering **429 Too Many Requests** past the cap.
5. **Brute force**: This is guessing, again and again, until something works, like trying passwords one after another.
6. **Reverse proxy**: This is a server in front of ours, like Caddy or a cloud load balancer, that receives requests from the internet and passes them on. It changes who our app thinks the caller is — the last section's whole problem.

## Step 1: security headers, one middleware
<!-- bite: 204e898d-d355-4ebc-8d84-68d2f17918ab -->

No package needed: Starlette middleware is a function, and this one is short. `app/shared/security_headers.py`:

```python
from fastapi import Request

DOCS_PATHS = ("/docs", "/redoc", "/openapi.json")


async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith(DOCS_PATHS):
        # Swagger UI / ReDoc load their assets from a CDN; give the docs pages their own looser policy.
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self' https://cdn.jsdelivr.net; "
            "style-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'"
        )
    else:
        response.headers["Content-Security-Policy"] = "default-src 'none'"
    return response
```

Register it in `create_app` with the other middleware. Now compare the headers before and after:

```bash
curl -sI http://127.0.0.1:8000/v2/menu
```

You'll see a handful of new headers. The ones that matter most for an API:

1. **`X-Content-Type-Options: nosniff`**: "Don't guess what this is; believe my `Content-Type`." Without it, a browser might decide an uploaded "image" is really HTML and run it.
2. **`Strict-Transport-Security`**: "For the next year, only ever talk to me over HTTPS." After one visit, the browser refuses plain HTTP, so nobody on the café Wi-Fi can read tokens.
3. **`Content-Security-Policy`**: "Only run scripts and load things from these places." It matters most for HTML pages, like our Swagger docs — which is why those paths get their own, looser policy above instead of breaking `/docs` for the whole API.
4. **`X-Frame-Options` / `frame-ancestors`**: "Don't let other sites put me in a frame", which stops tricks where your page is hidden under someone else's button.

(Unlike Express, there is no `X-Powered-By` banner to remove: uvicorn does not advertise a framework version. One less line of defence to write by hand — and one less thing to forget.)

## Step 2: CORS, and what it isn't
<!-- bite: bd2812b2-fe42-47ee-880f-a25284085f0f -->

First, the most important sentence about CORS: **CORS is not a lock on your API.** It only affects JavaScript running in a **browser**. `curl`, a phone app, Postman and an attacker's script ignore it entirely. Every real protection — authentication, authorization and rate limits — must work without it.

So what *is* it for? Browsers have a rule called the **same-origin policy**: a page from `evil.example` can *send* requests to `api.mamaput.example`, but it can't *read* the responses, unless our server says that origin is allowed. That protects Ada: if she's logged in to a Mama Put website, a random site she visits can't quietly read her orders through her browser.

Mama Put's phone app isn't a browser, so it needs no CORS at all. But the kitchen has a web dashboard at `https://kitchen.mamaput.example`, and that one does. Starlette ships the middleware, so this is configuration, not a package:

```python
from starlette.middleware.cors import CORSMiddleware

ALLOWED_ORIGINS = ["https://kitchen.mamaput.example", "https://mamaput.example"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-API-Version"],
    expose_headers=["X-Request-Id", "Deprecation", "Sunset"],
    max_age=600,
)
```

1. **`allow_origins`**: an allow-list. A request with no `Origin` header isn't from a browser page (it's `curl` or the phone app), so CORS doesn't apply and we let it through to the normal checks. A browser page from an origin not on the list gets no CORS headers, so its JavaScript can't read the answer.
2. **`allow_headers`**: the request headers a browser page may send. `Authorization` is needed for tokens. (Idempotency's header joins this list in Idempotency 1.)
3. **`expose_headers`**: by default, browser code can only read a few response headers. We let the dashboard read the request ID and the deprecation headers.
4. **`max_age=600`**: before a "non-simple" request (one with `Authorization`, say), the browser sends an `OPTIONS` **preflight** asking "may I?". `max_age` lets it remember the answer for 10 minutes instead of asking every time.

Never write `allow_origins=["*"]` together with credentials. And move the origin list to config in [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], since staging and production have different websites.

## Seeing what CORS does
<!-- bite: c7ad90a4-8428-456a-9927-3a631cfcb737 -->

Three callers, one API. Only the browser pages are affected.

![What CORS does and doesn't do: a page on evil.example can send a request in Ada's browser, but the browser hides the answer unless our server lists that origin; a page on kitchen.mamaput.example is listed and can read it; the phone app and curl never ask about CORS, so only authentication decides for them](../../../images/fa-cors.svg)

## Step 3: rate limiting, in process (for now)
<!-- bite: a2ec3c51-67c7-4a0a-bda0-914fe7f0b2a5 -->

Two limits, for two different dangers. FastAPI has no built-in limiter, so this lesson writes the small thing itself — a fixed-window counter in a dict — and says plainly where its limits live (this process's memory) before Caching with Redis 2 replaces the store, exactly as Express's arc did.

First, the 429 needs a home in our error kinds. `app/shared/errors.py` gains one kind (`"rate_limited"` in the `ErrorKind` literal, `429` in `STATUS`), so a refusal answers through the same problem machinery as everything else.

`app/shared/rate_limits.py`:

```python
import time
from collections import deque

from fastapi import Request, Response

from app.shared.errors import AppError


def client_ip(request: Request, hops: int) -> str:
    peer = request.client.host if request.client is not None else "unknown"
    if hops <= 0:
        return peer
    forwarded = request.headers.get("x-forwarded-for")
    if not forwarded:
        return peer
    parts = [part.strip() for part in forwarded.split(",") if part.strip()]
    return parts[-hops] if len(parts) >= hops else peer


class FixedWindowLimiter:
    def __init__(self, limit: int, window_seconds: int):
        self._limit = limit
        self._window = window_seconds
        self._hits: dict[str, deque[float]] = {}

    def _current(self, key: str, now: float) -> deque[float]:
        hits = self._hits.setdefault(key, deque())
        while hits and hits[0] <= now - self._window:
            hits.popleft()
        return hits

    def take(self, key: str) -> tuple[bool, int, int]:
        now = time.monotonic()
        hits = self._current(key, now)
        if len(hits) >= self._limit:
            return False, 0, max(0, int(hits[0] + self._window - now) + 1)
        hits.append(now)
        return True, self._limit - len(hits), max(0, int(hits[0] + self._window - now) + 1)

    def peek(self, key: str) -> tuple[bool, int, int]:
        now = time.monotonic()
        hits = self._current(key, now)
        remaining = max(0, self._limit - len(hits))
        reset = int(hits[0] + self._window - now) + 1 if hits else 0
        return len(hits) < self._limit, remaining, max(0, reset)

    def record(self, key: str) -> None:
        self._current(key, time.monotonic()).append(time.monotonic())


def _set_rate_headers(response: Response, limit: int, remaining: int, reset: int) -> None:
    response.headers["RateLimit-Limit"] = str(limit)
    response.headers["RateLimit-Remaining"] = str(remaining)
    response.headers["RateLimit-Reset"] = str(reset)


def _too_many() -> AppError:
    return AppError(
        "rate_limited", "too-many-requests",
        "You're sending requests too quickly. Wait a little and try again.",
    )
```

**A general limit for everything**, as an app-level dependency (FastAPI runs app dependencies on every route):

```python
def create_general_limit(limit: int = 600, window_seconds: int = 900, hops: int = 0):
    limiter = FixedWindowLimiter(limit, window_seconds)

    async def general_limit(request: Request, response: Response):
        allowed, remaining, reset = limiter.take(client_ip(request, hops))
        _set_rate_headers(response, limit, remaining, reset)
        if not allowed:
            raise _too_many()

    return general_limit


# in create_app:
app = FastAPI(..., dependencies=[Depends(create_general_limit(hops=proxy_hops))])
```

**A strict limit for logging in**, so password guessing becomes hopeless — with an honest FastAPI difference from Express: there, the limiter could *skip successful requests* because it sat in the response path. A dependency runs *before* the handler, so it cannot know the outcome. So the login guard is check-then-record: the dependency peeks (refusing past the cap), and the login handler records a failure only when authentication actually fails:

```python
class LoginGuard:
    def __init__(self, hops: int):
        self._limiter = FixedWindowLimiter(limit=5, window_seconds=900)
        self._hops = hops

    async def dependency(self, request: Request, response: Response):
        key = client_ip(request, self._hops)
        allowed, remaining, reset = self._limiter.peek(key)
        _set_rate_headers(response, 5, remaining, reset)
        if not allowed:
            raise _too_many()

    def record_failure(self, request: Request) -> None:
        self._limiter.record(client_ip(request, self._hops))


# in the login route:
@auth_router.post("/login", dependencies=[Depends(login_guard.dependency)])
async def login(body: LoginIn, request: Request):
    try:
        return {"data": await auth_service.login(body)}
    except AppError:
        login_guard.record_failure(request)
        raise
```

Five failed logins per 15 minutes means an attacker gets 480 guesses a day, not millions. Against a 10-character password, that's nothing. And because only *failures* are recorded, Ada isn't locked out by her own good logins on two phones — the skip-successful behaviour, rebuilt at the handler where the outcome is known.

With the `RateLimit-*` headers on every response, clients can see where they stand (how many are left and when the window resets), and a 429 says how long to wait. Well-behaved clients slow down by themselves.

These limits count per **IP address** (via `client_ip`). Two things about that:

1. **Behind a reverse proxy, every request seems to come from the proxy.** Then *everyone* shares one limit, and one busy minute locks out all customers. The proxy puts the real address in the `X-Forwarded-For` header, and we tell the limiter how many proxies to trust (`BEHIND_PROXY_HOPS`, default 0 — our laptop has none):

   (`client_ip` above: `hops=0` ignores `X-Forwarded-For` entirely and uses the peer.)

   Exactly the number of proxies you really have. Set it higher than reality and an attacker can send their own `X-Forwarded-For` with a fake address, giving them a fresh limit on every request.

2. **The counts live in this process's memory.** Run two copies of the app and each counts separately, so the real limit is double. Restart, and the counts reset. In [[backend/frameworks/fastapi/05-what-real-products-need/045-caching-2|Caching with Redis 2]], with Redis running, the limiter gets a shared store behind the same dependency shape — the routes and `429` problem won't change.

For login, attackers spread guesses across many addresses, so per-address limits aren't enough by themselves. A good next step is a second limit keyed on the **email** being tried, so one account can't get 5 guesses from each of a thousand addresses (the Practice adds it, in the handler where the validated email is known).

## Seeing the two limits
<!-- bite: 24a261fa-fa34-4b0d-b062-21deece93571 -->

The two limits from this step, with the numbers Mama Put uses — and how the real client address is picked behind a proxy.

![Two rate limits: everything shares 600 requests per 15 minutes per caller, about 40 a minute; login allows 5 failed attempts per 15 minutes, so the sixth wrong password gets 429 Too Many Requests with RateLimit headers](../../../images/fa-login-limit.svg)

![Choosing the real client address: with hops 0 the peer wins and any X-Forwarded-For is ignored; with hops 1 the last forwarded entry is the client; each configured hop walks one entry left, so forged headers only win when hops exceed the real proxy count](../../../images/fa-client-ip.svg)

## The Python in this lesson
<!-- bite: 5a454741-851e-4b96-a496-8d6b8093f7f2 -->

1. **`deque` + `popleft()`**: A double-ended queue is the sliding-window structure: append timestamps on the right, drop expired ones from the left. `time.monotonic()` stamps are immune to clock changes, which is what you want for windows.
2. **`response: Response` as a dependency parameter**: FastAPI hands dependencies the response object too, so a dependency can set headers (`RateLimit-*`) that the handler's eventual response carries. Setting headers in a dependency is the standard trick; returning the response is the handler's job.
3. **`dependencies=[Depends(general_limit)]` on the app**: App-level dependencies run for every route. That's the whole "limit everything" mechanism in one line — no per-route repetition to forget.
4. **`async def dependency(self, request, response)` guarded by a class**: The login guard is an object with a method used as the dependency and a plain method the handler calls. Bound methods are callables, so `Depends(login_guard.dependency)` works and keeps the limiter instance shared.
5. **`request.client.host`**: The direct peer address (what uvicorn connected to). `None` happens behind some test transports — hence the `"unknown"` fallback instead of a crash in the limiter key.

## Your project so far
<!-- bite: dc9edd5a-98c3-4e46-b967-06ab5a751220 -->

```text
mama-put/
├── .env.example                  ← gains BEHIND_PROXY_HOPS=0 (number of trusted proxies)
└── app/
    ├── factory.py                ← security_headers + CORS middleware; general limit as an
    │                                 app-level dependency; login guard wired into auth routes
    ├── auth/
    │   └── routes.py             ← /login behind LoginGuard (check, then record failures)
    └── shared/
        ├── security_headers.py   ← NEW: nosniff/HSTS/CSP/frame/referrer, by path
        ├── rate_limits.py        ← NEW: FixedWindowLimiter, client_ip(hops), LoginGuard
        └── errors.py             ← ErrorKind gains "rate_limited" (429)
```

Only the changed files are shown.

## Common mistakes
<!-- bite: dd732af1-29f5-4cfb-bff5-a4c3de1d24ae -->

1. **Thinking CORS protects the API.** It only stops browser pages reading responses. Everything else ignores it.
2. **`allow_origins=["*"]` with credentials.** Either browsers refuse it, or you've let every site in.
3. **`BEHIND_PROXY_HOPS` set higher than reality.** Attackers fake `X-Forwarded-For` and get unlimited fresh limits. Set the real number of proxies.
4. **Rate-limiting login like everything else.** Login needs a much stricter limit than reading the menu.
5. **Counting successful logins against the login limit.** Record failures (the handler knows), not attempts — or Ada locks herself out on her own phones.
6. **Forgetting the counts are per-process.** Two app copies double every limit until Redis shares the store (Caching with Redis 2).

## Check your understanding
<!-- bite: 5293c5a1-790f-4b18-b018-1191b0c82d32 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f6607d3a" -->
   A phone app and `curl` both call `GET /v2/orders` with Ada's token. Does CORS affect either?

   - [x] No; CORS only applies to browser pages
   - [ ] Yes, both are blocked without Access-Control-Allow-Origin
   - [ ] Only curl is blocked
   - [ ] Only the phone app is blocked

   <details><summary>Answer</summary>

   CORS only applies to JavaScript in a browser page reading a response from another origin. Neither is a browser page, so only authentication and authorization apply.

   </details>

2. <!-- q: open id="9814641a" -->
   Express's login limiter could skip successful requests automatically. Why does FastAPI's version record failures in the handler instead, and what misbehaviour does that prevent?

   <details><summary>Answer</summary>

   A dependency runs before the handler, so it cannot know whether the login succeeded. Counting attempts instead would punish Ada for logging in correctly on two phones. Recording only failures (in the handler, where the outcome is known) keeps the stricter limit aimed at guessing.

   </details>

3. <!-- q: open id="51caed89" -->
   You deploy behind a load balancer and leave `BEHIND_PROXY_HOPS=0`. What do customers notice at lunchtime?

   <details><summary>Answer</summary>

   Every request seems to come from the load balancer's address (the peer), because `client_ip` ignores `X-Forwarded-For` at hops=0. All customers share one general limit, and at lunchtime everyone starts getting 429s together. Set hops to the real proxy count (1 here).

   </details>

4. <!-- q: exact id="c1f654e8" answer="40" -->
   The general limit is 600 requests per 15 minutes per caller. On average, how many requests a minute is that?

   <details><summary>Answer</summary>

   600 / 15 = 40.

   </details>

5. <!-- q: exact id="150f3400" answer="20" -->
   The login limit allows 5 failed attempts per 15 minutes. An attacker tries passwords non-stop for one hour against one account, from one address. At most how many guesses do they get?

   <details><summary>Answer</summary>

   5 per 15-minute window × 4 windows = 20 guesses an hour. A list of 10,000 likely passwords would take over 20 days.

   </details>

## Practice
<!-- bite: 5e5e2fd3-a0f0-4076-a5f7-888a7976a55c -->

1. Add a second login limit keyed on the email address (10 failures per hour per email), recorded in the login handler alongside the per-IP guard, so one account can't be guessed from many addresses.
2. From the browser console on any other website, run `fetch("http://127.0.0.1:8000/v2/menu").then(r => r.json())`.

**Done when** the sixth wrong password in 15 minutes gets 429 with `RateLimit` headers (and a correct login after four failures still works), the browser console shows a CORS error for the other website, and `curl -sI http://127.0.0.1:8000/v2/menu` shows `nosniff` and `Strict-Transport-Security`.

## Before moving on
<!-- bite: 8f2c5b5e-3b05-4181-be7d-ac6b50079e1a -->

Browsers get headers that keep them safe, only Mama Put's own websites may read answers in a browser, and guessing passwords is now hopeless.

But nothing limits *how big* or *how slow* a request can be, and Mama wants dish photos, which means accepting files from strangers.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/031-security-2|Security 2: Limits, Uploads and the Boring Things]]. Size limits and timeouts, photo uploads checked by their real bytes, and the everyday habits that stop most attacks.

## Related
<!-- bite: 750f4a1c-d63c-471c-8a53-0e35475fdf51 -->

- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] — the ideas in any framework
- [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Previous: Authorization 2]]

## About this lesson
<!-- bite: b63723a5-e568-401f-95ff-4e5107be3dc7 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]] in FastAPI/Starlette idiom, and not run. Differences pinned: headers are one hand-written middleware (no helmet equivalent needed; uvicorn sends no powered-by banner); CORS is Starlette's built-in `CORSMiddleware`; rate limiting is a small in-process fixed-window limiter as app/route dependencies, with the login guard recording *failures* in the handler because a dependency runs before the outcome is known (Express's limiter could skip successes from the response path); client-IP trust is an explicit `BEHIND_PROXY_HOPS` count instead of a trust-proxy setting. Counts live in per-process memory until Caching with Redis 2 shares the store. Live-check risks: middleware registration order (security headers vs CORS vs request-ID on error responses), app-level dependency behaviour on `/docs` routes, `RateLimit` headers surviving problem responses via the injected `Response`, and `request.client` shape under the test transport.
- **Level:** Intermediate → Advanced. Lesson 30, part 1 of 2 on security, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers security headers as middleware, what CORS is and isn't (same-origin policy, allow-lists, preflights, exposed headers), general and login rate limits as dependencies with `RateLimit` headers and a 429 problem, and proxy-aware client IP selection.
