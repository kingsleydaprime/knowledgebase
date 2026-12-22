---
id: 6b67a92c-babd-4f9e-975f-0c88496fefc1
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

**Invalidation is making sure a cached copy stops being used once the real data has changed.**

## Before you start
<!-- bite: 353e89d9-c0c9-423d-bb9b-1fb3d23b883e -->

You should have the cache Redis and `get_or_load` from [[backend/frameworks/fastapi/05-what-real-products-need/044-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Keep the cache honest when the menu changes, with generation numbers.
2. Use HTTP caching (`Cache-Control`, `ETag`) so phones don't even ask, and keep personal answers out of shared caches.
3. Move the rate limits from Security 1 into Redis, so every server shares them, and test the cache.

## What invalidation is
<!-- bite: 9846a7d1-7a8b-46c1-8c6d-707580da9d30 -->

The menu is cached, but a price change takes up to 10 seconds to show, and phones still ask every time. So how do we make an edit show at once, and how do phones avoid asking at all? **Invalidation is the hard half of caching: storing a copy is easy, knowing when it's wrong is not.**

This is part 2 of 2. We invalidate with generations, add HTTP caching, share the rate limits, and test it all.

## Where we stopped
<!-- bite: 6e8f91e5-fc3e-4237-bd6f-39ca15ef81c5 -->

Part 1 caches the menu for 10 seconds. A staff edit shows only when the copy expires, every phone still sends a full request each time, and the rate limits still live in each server's memory.

## Terms used in this lesson
<!-- bite: 94b093e3-f68a-43c3-8c95-738679962056 -->

1. **Invalidation**: This is removing or replacing a cached copy because the real data changed.
2. **HTTP caching**: This is caching done by the client or a proxy, guided by headers like `Cache-Control` and `ETag`, so some requests never reach us at all.

## Step 1: keeping it honest, with generations
<!-- bite: 0cfdbd9c-7879-4164-afa9-9907faefc5bc -->

Now the hard part, the one in the famous joke ("there are only two hard things in computer science: cache invalidation and naming things").

When Mama changes the price of jollof, which keys must go? `menu:…:dish:1`, obviously. But also *every* list that contains jollof: page 1, page 1 sorted by price, the search for "rice", the filter for "under ₦2,000"... We don't know which of those exist, and searching Redis for them (`KEYS menu:*`) is slow and blocks Redis for everyone while it runs.

So we don't find them. We make them unreachable. Every menu key starts with a **generation number**: `menu:7:list:...`. When anything on the menu changes, `bump("menu")` adds one to the generation. Now every request builds keys starting `menu:8:`, which don't exist yet, so they miss and load fresh data. The old `menu:7:` keys are never read again, and quietly expire within 10 seconds (or get evicted, because nobody uses them).

One `INCR`, and the whole menu cache is new. It costs one extra tiny Redis read per request (the generation), which is worth it. `RedisCache` gains the two methods:

```python
async def generation(self, namespace: str) -> int:
    raw = await self._read(f"gen:{namespace}")
    return int(raw) if raw is not None else 0


async def bump(self, namespace: str) -> None:
    try:
        await self._client.incr(f"gen:{namespace}")
    except redis.RedisError as err:
        print(f"cache bump FAILED, stale data possible until TTL: {namespace} {err}")
```

The order of things in a write matters: **write to the database first, then bump.** Bump first, and a request in between could load the *old* data under the *new* generation and keep it for 10 seconds. So every menu write — create, update, remove, photo upload, and the worker's thumbnail processing from Background Jobs 1 — ends with `await self._cache.bump("menu")` *after* its repository call returns.

And what if the bump fails, because the cache Redis is down at that moment? The old data stays until its TTL runs out: at most 10 seconds of stale menu. That's why the TTL exists even though we invalidate: it's the backstop that limits how wrong the cache can ever be. **Always set a TTL**, even on things you invalidate by hand.

Placing an order changes `portions_left` but doesn't bump the generation. That's the choice from part 1, Step 1: at lunch, bumping on every order would empty the cache every few seconds, and the cache would do nothing. Ten seconds of slightly old portion counts is the price, and the conditional `UPDATE` makes it safe to pay.

## Seeing a generation bump
<!-- bite: 759ac6a1-ad2a-4ffa-97cc-61dcd3ea9b7a -->

One price change, from write to the next request.

![Invalidation with generations: reads use keys under menu generation 7; staff update the dish in Postgres first, then bump makes the generation 8, so the next request builds a menu:8 key, misses and loads the new price, while the old menu:7 keys are never read again and expire within the TTL](../../../images/fa-generations.svg)

## Step 2: HTTP caching, so phones don't even ask
<!-- bite: bc18b966-78fc-4ba0-bb50-ca0393b8e970 -->

Redis saves Postgres the work. HTTP caching can save the *request*.

**`ETag` and 304.** In Express, `res.json` adds an `ETag` header for free. Starlette doesn't, so the menu list route earns one by hand — and this is where FastAPI's response handling needs care. The route builds the envelope JSON itself, fingerprints the exact bytes, and answers `304` with no body when the phone's `If-None-Match` matches:

```python
import hashlib
import json


@menu_router.get("/menu")
async def list_menu(request: Request, query: Annotated[ListMenuQuery, Query()]):
    data = await menu_service.list(query)              # the cached rows, presented
    body = json.dumps({"data": data}).encode()
    etag = '"' + hashlib.sha256(body).hexdigest()[:16] + '"'
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers={"ETag": etag})
    logged_in = getattr(request.state, "user", None) is not None   # auth peek, Idempotency 1
    cache_control = "private, max-age=0, must-revalidate" if logged_in else "public, max-age=10"
    return Response(body, media_type="application/json",
                    headers={"ETag": etag, "Cache-Control": cache_control})
```

Read the wrinkle honestly: returning a bare `Response` bypasses the `response_model=Envelope[...]` validation this route normally gets, so *this* route serialises by hand and the contract tests from Testing 2 are what keep its shape pinned. That's the price of conditional requests in FastAPI, and it's worth paying once, in one route.

Try it:

```bash
curl -i http://localhost:8000/v2/menu
# ETag: "8fe32e407a1038ee"
curl -i http://localhost:8000/v2/menu -H 'If-None-Match: "8fe32e407a1038ee"'
# HTTP/1.1 304 Not Modified
```

(The route still builds the response to work out the fingerprint, so this saves bandwidth, not our work. Redis is what saves our work.)

**`Cache-Control`** tells clients and proxies how long they may reuse a response without asking at all:

1. **`public, max-age=10`** for logged-out visitors: anyone (the phone, a CDN in front of us) can reuse this for 10 seconds.
2. **`private`** when someone is logged in, because staff responses contain more. `private` means "only this person's own device may keep it", never a shared proxy. The logged-in check is the auth-peek identity from Idempotency 1's middleware (`request.state`), not a second token verification.

And for anything personal (orders, payments, `/auth`), send `Cache-Control: no-store`. A shared computer at a cyber café shouldn't keep Ada's order history on its disk. One small middleware on the stack does it once, by path prefix:

```python
async def no_store_middleware(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith(("/orders", "/auth", "/payments")) or "/orders" in request.url.path:
        response.headers["Cache-Control"] = "no-store"
    return response
```

(Register it like the other middleware in the factory; the Testing 1 stack-order lesson applies.)

## Seeing an ETag revalidation
<!-- bite: 5d2c5be6-1926-4a23-9ee2-30be89300caa -->

What `ETag` saves, and what it doesn't.

![HTTP caching for the menu: the route sends an ETag fingerprint of the body; the phone revalidates with If-None-Match and gets 304 with no body when it matches, saving bandwidth but not our work; Redis is what saves the work, because the body is still built to fingerprint it](../../../images/fa-etag.svg)

## Step 3: rate limits, shared at last
<!-- bite: 857e426b-1e47-4481-afab-829a9d8e6ff6 -->

Security 1 left a known weakness: the rate-limit counts live in each server's memory, so three servers means triple the limit, and a restart resets everyone. Now for the second Redis — the one for things that must not be evicted:

```bash
docker run -d --name mama-put-redis -p 6379:6379 redis:7 \
  redis-server --maxmemory 256mb --maxmemory-policy noeviction --save ""
```

`noeviction`: when full, Redis refuses new keys instead of deleting old ones. Rate-limit counters expire on their own when their window ends, so they don't pile up; and an evicted counter for an attacker is a fresh five guesses. In `.env`: `REDIS_URL=redis://localhost:6379`.

The limiter behind Security 1's dependency swaps its store, not its shape. Counting becomes one `INCR` plus a window expiry, done atomically by a tiny Lua script so two servers can't both slip past the edge:

```python
COUNT_SCRIPT = """
local n = redis.call('INCR', KEYS[1])
if n == 1 then redis.call('EXPIRE', KEYS[1], ARGV[2]) end
return n
"""


class RedisRateLimiter:
    def __init__(self, client: redis.Redis):
        self._client = client

    async def hit(self, key: str, limit: int, window_seconds: int) -> bool:
        """True if this call is within the limit."""
        try:
            count = await self._client.eval(COUNT_SCRIPT, 1, key, window_seconds)
        except redis.RedisError:
            return True            # limits store down: fail open, and log it loudly
        return count <= limit
```

The general limiter (600 per 15 minutes per IP, Security 1's numbers) and the login guard (5 failures per 15 minutes) both become `hit("rl:general:<ip>", ...)` / `hit("rl:login:<ip>", ...)` calls on the *same* dependency the routes already use — no route code changes, which is the point of having hidden the store behind it in Security 1. (Fail-open here is a deliberate, logged choice for the general limiter; the login guard failing open is the known weakness this trade accepts while Redis is down — the alternative, refusing all logins because a counter store died, is worse.)

This lesson adds no routes, so the OpenAPI contract pin stays at **85**.

## Step 4: testing the cache
<!-- bite: bb7c2920-0700-4eca-af0e-9436993f518a -->

1. **An in-memory `Cache`** for the fast tests: a `dict` with the same `get_or_load`/`generation`/`bump` methods, TTLs ignored. Most HTTP tests should behave the same with or without a cache, which is itself a good test.
2. **The invalidation test**, the one that matters most (Testing 1's `ASGITransport` style):

```python
async def test_new_price_shows_after_staff_edit():
    app = build_test_app(cache="memory")
    staff = await login(app, "staff")
    before = await get(app, "/v2/menu/1")
    await patch(app, "/v2/menu/1", token=staff, json={"price_naira": 2000})
    after = await get(app, "/v2/menu/1")
    assert after["data"]["price_naira"] == 2000
```

3. **The "Redis is down" test**: build the app with a cache whose every method raises, and check `GET /v2/menu` still answers 200. That's the fail-open promise, checked.
4. **The stampede test**: a fake repository that counts calls and awaits `asyncio.sleep(0.05)`; fire 20 `list` calls at once with `asyncio.gather`; check the repository ran **once**.
5. **The ETag walk**: `GET /v2/menu`, capture the `ETag`, revalidate with `If-None-Match`, assert 304 and an empty body.

## The Python in this lesson
<!-- bite: 645ca8d1-e8fe-46f9-95b5-86b63a9cb60c -->

1. **`await client.incr(f"gen:{namespace}")`**: `INCR` is Redis's one-command counter increment, atomic server-side — the whole generation bump is this one call.
2. **`hashlib.sha256(body).hexdigest()[:16]`**: The fingerprint as hex text, cut to 16 characters. Quoted, because `ETag` values are quoted strings by the HTTP spec.
3. **`request.headers.get("if-none-match")`**: Starlette lower-cases header names, so the lookup is written lower-case; the client may send any casing.
4. **`client.eval(script, 1, key, window)`**: Runs the Lua script on the server. The `1` is "how many keys follow"; atomicity is the point — `INCR` and the first-time `EXPIRE` happen as one step.
5. **`getattr(request.state, "user", None)`**: The auth-peek identity from Idempotency 1, read defensively: the attribute exists only when the peek middleware ran and found a token.

## Your project so far
<!-- bite: 71338f0c-a8a2-4018-a50f-92e0fe833c95 -->

```text
mama-put/
├── .env · .env.example           ← NEW: REDIS_URL (port 6379, noeviction)
├── app/
│   ├── factory.py                ← builds the limits client too; no_store middleware in the stack
│   ├── menu/
│   │   └── service.py            ← every write bumps "menu" after the repository call
│   ├── worker.py                 ← builds the cache, so processed photos bump the menu
│   └── shared/
│       ├── cache.py              ← gains generation() and bump()
│       ├── cache_memory.py       ← NEW: the dict-based cache for tests
│       └── rate_limiter.py       ← RedisRateLimiter behind Security 1's dependency
└── openapi.json                  ← unchanged: 85 operations
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 96e21c80-daba-40ba-8b18-8e37aa02cbb1 -->

1. **Invalidating before writing.** A request in between re-caches old data. Write, then bump.
2. **Finding keys with `KEYS`.** It blocks Redis while it scans every key. Use generations (or delete exact keys you know).
3. **`public` on responses for logged-in users**, or caching personal data at all. Use `private` or `no-store`.
4. **Hand-rolled ETag routes without contract tests.** Returning a bare `Response` bypasses `response_model`; Testing 2's contract test is what keeps the shape honest.
5. **Counters in the cache Redis.** `allkeys-lru` will evict an attacker's counter and hand back free guesses. Counters live in the `noeviction` store.

## Check your understanding
<!-- bite: 107d16d6-608b-4cee-8cbd-9ac312671565 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f06c120d" -->
   Mama changes the price of jollof. With generations, which cache keys get deleted?

   - [x] None directly; the generation changes and old keys expire on their own
   - [ ] Every key starting with menu:
   - [ ] Only the jollof key
   - [ ] The whole cache Redis is flushed

   <details><summary>Answer</summary>

   `bump("menu")` increases the generation, so new requests build new keys; the old ones are never read again and expire within the TTL.

   </details>

2. <!-- q: open id="8d5eb89a" -->
   Why do we bump *after* writing to Postgres, not before?

   <details><summary>Answer</summary>

   If we bumped first, a request arriving between the bump and the write would miss the new generation's key, load the *old* data from Postgres, and cache it under the *new* generation, where it would stay for the whole TTL.

   </details>

3. <!-- q: exact id="aaa9b0ab" answer="304" -->
   A phone sends `GET /v2/menu` with `If-None-Match` set to the menu's current `ETag`. What status does it get?

   <details><summary>Answer</summary>

   304 Not Modified: no body, the phone uses its own copy.

   </details>

4. <!-- q: mcq id="acb812fa" -->
   Which `Cache-Control` should `GET /v2/orders` (Ada's own orders) send?

   - [x] no-store
   - [ ] public, max-age=60
   - [ ] public, max-age=10
   - [ ] no header; caches know

   <details><summary>Answer</summary>

   Personal data must not be stored by shared caches, or by the browser at all here.

   </details>

5. <!-- q: open id="be9d6387" -->
   Before this lesson, why did three servers effectively triple the login rate limit?

   <details><summary>Answer</summary>

   Each server counted failed logins in its own memory, so an attacker spread over three servers got five tries on each. With the counts in Redis, all servers share one count.

   </details>

## Practice
<!-- bite: 5b5dd73d-9c45-4cc0-aa42-30d41a5f1b44 -->

1. Write the five tests from step 4.
2. Add `bump("menu")` to every menu write, including photo upload and the worker's thumbnail processing. Write a test for each.
3. Add a counter of cache hits and misses (two integers on the cache object are fine for now) and show it on the admin queues route from Background Jobs 2.

**Done when** `GET /v2/menu` hits Postgres at most once every 10 seconds under repeated requests, a staff edit shows on the very next request, stopping the cache container leaves the menu working, a repeated request with `If-None-Match` gets 304, and the login rate limit holds across two copies of the server running on different ports.

## Before moving on
<!-- bite: 641fc837-0354-48fa-8891-adc8c8c7e3f2 -->

The menu now comes from memory in a millisecond, stays honest when Mama edits it, survives the cache dying, and doesn't stampede at lunch. The rate limits are finally shared between servers.

Mama has a new use for all this. She's printing flyers and sending SMS for the December promo, and the link to the promo page is far too long for either. A short link is a tiny feature with a big problem inside it: when the SMS goes out, one link gets hundreds of clicks a second, which is exactly the kind of load a cache is for.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/046-short-links-1|Short Links 1: Codes, Redirects and Safe Destinations]]. Codes that can't collide, links that can only go where Mama trusts, and the right redirect.

## Related
<!-- bite: b7ea0512-8533-418a-974f-b93a7a3a1346 -->

- [[backend/frameworks/fastapi/05-what-real-products-need/044-caching-1|Previous: Caching with Redis 1]]
- [[backend/frameworks/fastapi/03-designing-the-api-properly/017-listing-1|Listing 1]] — the queries whose answers we now cache
- [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1]] — where the rate limits started

## About this lesson
<!-- bite: 08403412-725b-4014-9502-380f3f22642d -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/045-caching-2|Caching with Redis 2]] in FastAPI/redis-py idiom, and not run. Adaptations pinned: generations are part 1's key scheme completed (`INCR` bump after the Postgres write, TTL as backstop); `ETag`/`304` is handled by hand in the menu route because Starlette adds no automatic fingerprint, with the honest cost stated — a bare `Response` bypasses `response_model`, so contract tests guard the shape; the logged-in check reuses Idempotency 1's auth-peek `request.state` identity instead of re-verifying tokens; rate limits move to a second, `noeviction` Redis behind Security 1's existing dependency, counted by a 4-line Lua `INCR` script, failing open (loudly logged) while that store is down. No routes added: contract pin stays 85. Live-check risks: redis-py `eval` argument encoding in the installed version, `304` handling through this subject's middleware stack (request-id and security headers on a bodyless response), header casing for `if-none-match`, and the no-store middleware's path matching across the version mounts.
- **Level:** Advanced. Lesson 45, part 2 of 2 on caching, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers invalidation with generation numbers (write, then bump), HTTP caching with `Cache-Control` and hand-built `ETag`/304 in FastAPI, `no-store` for personal routes, rate limits in a shared Redis behind the existing dependency, and testing the cache.
