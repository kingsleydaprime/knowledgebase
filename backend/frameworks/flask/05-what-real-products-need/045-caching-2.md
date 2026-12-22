---
id: e5306117-d63c-48c1-9400-e0501a6ec835
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

**Invalidation is making a stale copy stop being read.**

## Before you start
<!-- bite: 067f39a1-f93f-477c-8dd1-bc93ec991ec5 -->

You should have the cache-aside menu from [[backend/frameworks/flask/05-what-real-products-need/044-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]].

After this lesson you will be able to:

1. Invalidate instantly with generations — bump *after* the Postgres write — while the TTL stays as backstop.
2. Send hand-built `ETag`/`304` and `Cache-Control` on the menu list using Flask's own conditional-response mechanism, verified against a real client.
3. Move rate limits and the login guard onto a shared, no-eviction Redis with one atomic Lua counter, keeping the per-process fallback when Redis is absent.

## What invalidation is
<!-- bite: b686afd8-c59f-4534-bd24-38222d7f6d54 -->

The menu copy can now be ten seconds stale, phones re-ask for bytes they hold, and rate limits reset on every restart. So how do edits become visible at once, how do browsers stop asking, and how do limits survive? The honest version has two halves: a *prompt* half (edits become visible immediately, by making old keys unreachable) and a *backstop* half (a TTL, so anything the prompt half missed still dies young). Either half alone is a bug waiting for a busy day.

This is part 2 of 2. Generations, HTTP caching, shared limits, and testing the cache.

## Where we stopped
<!-- bite: 4fe25393-dc63-41d6-b507-5cbdf618924b -->

Part 1 left the menu cached for 10 seconds with no way to clear it on edit: Mama changes a price at 12:29:58 and customers see the old one until 12:30:08. The `generation` was already in the key shape, waiting for exactly this lesson.

## Terms used in this lesson
<!-- bite: d243a937-bb76-4b0b-978d-bbcf93f5f63b -->

1. **Generation**: This is a counter in Redis (`gen:menu`). Every menu key starts with the current generation, so bumping it makes every old key unreachable without finding or deleting anything.
2. **ETag**: This is a fingerprint of a response body, sent as a header. A client that sends it back in `If-None-Match` and matches gets a `304` with no body.
3. **Cache-Control**: This is the header that tells browsers and proxies how long a response may be reused without asking (`public`, `private`, `no-store`).

## Step 1: keeping it honest, with generations
<!-- bite: 66162eb4-af5d-4a6d-b55b-d364a918c356 -->

Now the hard part, the one in the famous joke ("there are only two hard things in computer science: cache invalidation and naming things").

When Mama changes the price of jollof, which keys must go? `menu:…:dish:1`, obviously. But also *every* list that contains jollof: page 1, page 1 sorted by price, the search for "rice", the filter for "under ₦2,000"... We don't know which of those exist, and searching Redis for them (`KEYS menu:*`) is slow and blocks Redis for everyone while it runs.

So we don't find them. We make them unreachable. Every menu key starts with a **generation number**: `menu:7:list:...`. When anything on the menu changes, `bump("menu")` adds one to the generation. Now every request builds keys starting `menu:8:`, which don't exist yet, so they miss and load fresh data. The old `menu:7:` keys are never read again, and quietly expire within 10 seconds (or get evicted, because nobody uses them).

One `INCR`, and the whole menu cache is new. It costs one extra tiny Redis read per request (the generation), which is worth it. `RedisCache` gains the two methods (sync spelling, same shape as part 1's helper):

```python
def generation(self, namespace: str) -> int:
    raw = self._read(f"gen:{namespace}")
    return int(raw) if raw is not None else 0

def bump(self, namespace: str) -> None:
    try:
        self._client.incr(f"gen:{namespace}")
    except redis.RedisError as err:
        print(f"cache bump FAILED, stale data possible until TTL: {namespace} {err}")
```

The order of things in a write matters: **write to the database first, then bump.** Bump first, and a request in between could load the *old* data under the *new* generation and keep it for 10 seconds. So every menu write — create, update, remove, photo upload, and the worker's thumbnail processing from Background Jobs 1 — ends with a bump *after* its repository call returns:

```python
def change(self, dish_id, changes):
    self.get(dish_id)
    dish = self._menu_repository.update(dish_id, changes)
    self._bump()                 # AFTER the Postgres write
    return dish
```

And what if the bump fails, because the cache Redis is down at that moment? The old data stays until its TTL runs out: at most 10 seconds of stale menu. That's why the TTL exists even though we invalidate: it's the backstop that limits how wrong the cache can ever be. **Always set a TTL**, even on things you invalidate by hand.

Placing an order changes `portions_left` but doesn't bump the generation. That's the choice from part 1, Step 1: at lunch, bumping on every order would empty the cache every few seconds, and the cache would do nothing. Ten seconds of slightly old portion counts is the price, and the conditional `UPDATE` makes it safe to pay.

## Seeing a generation bump
<!-- bite: bbb6ee57-58fb-4809-a051-8315c1a38f83 -->

One price change, from write to the next request.

![Invalidation with generations: reads use keys under menu generation 7; staff update the dish in Postgres first, then bump (INCR gen:menu) makes the generation 8, so the next request builds a menu:8 key, misses and loads the new price, while the old menu:7 keys are never read again and expire within the 10-second TTL backstop](../../../images/fl-generations.svg)

## Step 2: HTTP caching, so phones don't even ask
<!-- bite: bd8d738f-fe01-40f3-b0a6-0e98232fd672 -->

Redis saves Postgres the work. HTTP caching can save the *request*.

**`ETag` and 304.** Flask does not add an `ETag` header for free, so the menu list route earns one by hand — and here Flask's actual mechanism (verified against a real test client while this lesson was written, because the obvious guesses are wrong in instructive ways):

```python
def list_menu():
    query = parse_query(ListMenuQuery)
    items, total = menu_service.list(query)
    present_fn = presenter()
    response = ok(
        [pick(present_fn(item, getattr(g, "current_user", None)), query.fields) for item in items],
        meta={"page": query.page, "limit": query.limit, "total": total,
              "totalPages": -(-total // query.limit)},
    )
    # HTTP caching: fingerprint the exact body, let Werkzeug answer 304s.
    import hashlib as _hashlib
    token = _hashlib.sha256(response.get_data()).hexdigest()[:16]
    response.set_etag(token)
    logged_in = getattr(g, "current_user", None) is not None
    response.headers["Cache-Control"] = (
        "private, max-age=0, must-revalidate" if logged_in else "public, max-age=10"
    )
    return response.make_conditional(request)
```

Three Flask facts, each verified, each a trap if assumed:

1. **`response.set_etag(token)` takes the *unquoted* token.** Werkzeug quotes it for the header; passing an already-quoted token raises `ValueError: invalid etag` (caught in scratch on the first attempt — the catch-all turned it into a 500, which is how we know).
2. **`response.make_conditional(request)` does the `If-None-Match` work.** It compares the response's etag against `request.if_none_match` (Werkzeug's parsed form of the header — `token in request.if_none_match` also works unquoted, verified) and rewrites a match into a bare `304` with an empty body, keeping the `ETag` header for next time. Hand-rolling the 304 is possible but strictly worse: the framework path is one line and tested by its authors.
3. **The body is still built to fingerprint it.** Returning the conditional response bypasses nothing here except the wire: we compute the same bytes, save only the transfer. Redis is what saves our work; the ETag saves bandwidth. (And unlike the FastAPI sibling, whose bare-`Response` spelling bypasses its `response_model` validation, our `ok()` envelope is untouched — the shape is still the shape Testing 2's contract tests pin.)

Try it:

```bash
curl -i http://127.0.0.1:5000/v2/menu
# ETag: "8fe32e407a1038ee"
curl -i http://127.0.0.1:5000/v2/menu -H 'If-None-Match: "8fe32e407a1038ee"'
# HTTP/1.1 304 NOT MODIFIED
```

**`Cache-Control`** tells clients and proxies how long they may reuse a response without asking at all:

1. **`public, max-age=10`** for logged-out visitors: anyone (the phone, a CDN in front of us) can reuse this for 10 seconds.
2. **`private`** when someone is logged in, because staff responses contain more. `private` means "only this person's own device may keep it", never a shared proxy. The logged-in check is `g.current_user` from Authentication 3's hook — already loaded on every request, no second token verification.

And for anything personal (orders, payments, `/auth`, ticket issuance), send `Cache-Control: no-store`. A shared computer at a cyber café shouldn't keep Ada's order history on its disk. One small after-request hook on the app does it once, by path:

```python
@app.after_request
def no_store_personal(response):
    if any(p in request.path for p in ("/orders", "/auth", "/payments", "stream-tickets", "chat-tickets")):
        response.headers["Cache-Control"] = "no-store"
    return response
```

(Registered like the other hooks in `create_app`, after the security-headers hook; Testing 1's stack-order lesson applies — after-request hooks run in reverse registration order, and none of ours overwrite `Cache-Control` afterwards.)

## Seeing an ETag revalidation
<!-- bite: 754dc174-886c-49f6-902c-76711ec83dc8 -->

What `ETag` saves, and what it doesn't.

![HTTP caching for the menu in Flask: the route fingerprints the exact response body with set_etag (unquoted token) and calls make_conditional(request); the phone revalidates with If-None-Match and gets 304 with no body when it matches, saving bandwidth but not our work; Cache-Control is public max-age=10 logged-out and private logged-in; Redis is what saves the work, because the body is still built to fingerprint it](../../../images/fl-etag.svg)

## Step 3: rate limits, shared at last
<!-- bite: bdb14ada-9b01-47b5-9c2d-6477733d43fb -->

Security 1 left a known weakness: the rate-limit counts live in each server's memory, so three servers means triple the limit, and a restart resets everyone. Now for the second Redis — the one for things that must not be evicted:

```bash
docker run -d --name mama-put-redis -p 6379:6379 redis:7 \
  redis-server --maxmemory 256mb --maxmemory-policy noeviction --save ""
```

`noeviction`: when full, Redis refuses new keys instead of deleting old ones. Rate-limit counters expire on their own when their window ends, so they don't pile up; and an evicted counter for an attacker is a fresh five guesses. In `.env`: `REDIS_URL=redis://localhost:6379`.

The limiter behind Security 1's hooks swaps its store, not its shape. Counting becomes one `INCR` plus a window expiry, done atomically by a tiny Lua script so two servers can't both slip past the edge:

```python
COUNT_SCRIPT = """
local n = redis.call('INCR', KEYS[1])
if n == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end
return n
"""


class RedisRateLimiter:
    """Shared counters: one Lua INCR script, so two servers cannot slip past the edge."""

    def __init__(self, client):
        self._client = client

    def count(self, key: str, window_seconds: int) -> int | None:
        """The new count for this hit, or None when the store is down (fail open, logged)."""
        import redis as redis_lib
        try:
            return int(self._client.eval(COUNT_SCRIPT, 1, key, window_seconds))
        except redis_lib.RedisError as err:
            print(f"rate limit store down, failing open: {key} {err}")
            return None
```

(One index matters and scratch verified it: the window arrives as `ARGV[1]`, the first argument after the keys. `ARGV[2]` is `nil`, and the `EXPIRE` call errors — a counter without a TTL, failing silently in the one place you most want noise.)

The general limiter (600 per 15 minutes per IP, Security 1's numbers) and the login guard (5 failures per 15 minutes) both become `count("rl:general:<ip>", …)` / `count("rl:login:<email>", …)` calls on the *same* hooks and guard the routes already use — no route code changes, which is the point of having hidden the store behind them in Security 1. When `REDIS_URL` is absent (a laptop without either container), the limiter is `None` and the original per-process `TokenBucket`s run unchanged: the seam is the constructor argument, the fallback is part of the design, not an accident. (Fail-open here is a deliberate, logged choice for both limiters while Redis is down — the alternative, refusing all logins because a counter store died, is worse. The login guard failing open is the known weakness this trade accepts, stated plainly.)

The composition root wires it beside the cache client, only in the real-services path: `LoginGuard(limiter=RedisRateLimiter(limits_client))` and `create_general_limit(..., limiter=…)` replace their in-process defaults.

This lesson adds no routes, so the OpenAPI contract pin stays at **46**.

## Step 4: testing the cache
<!-- bite: a2fa2602-9c57-48d1-ba7f-1fa6b4b97e7e -->

1. **An in-memory `Cache`** for the fast tests: a `dict` with the same `get_or_load`/`generation`/`bump` methods (`InMemoryCache` from part 1). Most HTTP tests should behave the same with or without a cache, which is itself a good test.
2. **The invalidation test**, the one that matters most (Testing 1's test-client style):

```python
def test_new_price_shows_after_staff_edit():
    app, login = build_test_app()          # in-memory cache + repositories
    _staff, staff_token = login("staff")
    c = app.test_client()
    before = c.get("/v2/menu/1").get_json()["data"]
    c.patch("/v2/menu/1", json={"price_naira": 2000},
            headers={"Authorization": f"Bearer {staff_token}"})
    after = c.get("/v2/menu/1").get_json()["data"]
    assert after["price"] == 2000          # v2 shape; legacy says price_naira
```

3. **The "Redis is down" test**: build the app with a cache whose every method raises, and check `GET /v2/menu` still answers 200. That's the fail-open promise, checked.
4. **The stampede test**: a fake repository that counts calls and sleeps 50 ms; fire 20 concurrent `list` calls at the service from threads (the threaded spelling of the async gather); check the repository ran **once**.
5. **The ETag walk**: `GET /v2/menu`, capture the `ETag`, revalidate with `If-None-Match`, assert 304 and an empty body; logged-in, assert `Cache-Control` starts with `private`.

## The Python in this lesson
<!-- bite: a7d35163-ce7a-4c49-98df-3cef54f6ca56 -->

1. **`response.set_etag(token)` + `response.make_conditional(request)`**: Flask/Werkzeug's conditional-request pair. `set_etag` quotes an *unquoted* token (quoted input raises `ValueError`); `make_conditional` parses `request.if_none_match`, compares, and rewrites a match to a bodyless 304. Both verified against a real client in scratch.
2. **`client.eval(script, 1, key, window)`**: redis-py's Lua entry point. `numkeys=1`, the key is `KEYS[1]`, and the window is `ARGV[1]` — the index is the whole ballgame, as the scratch-verified `ARGV[2]`/nil failure showed. The script makes INCR-plus-first-EXPIRE atomic across servers.
3. **`INCR gen:<namespace>` as invalidation**: One atomic increment replaces every key in the namespace at once, with no `KEYS` scan and no deletion race. Orphaned old-generation keys die by TTL or eviction.
4. **Bump-after-write ordering**: The repository write commits first; only then does the generation move. Reversed, the window between bump and write loads stale data under the new generation for a full TTL.
5. **`g.current_user` as the privacy switch**: Authentication 3's hook already ran this request, so the logged-in check costs nothing and verifies nothing twice. `public` vs `private` is a read of state the app already paid for.

## Your project so far
<!-- bite: 3d8a988d-5ffc-4295-bb28-71b5a53b24a6 -->

```text
mama-put/
└── app/
    ├── main.py                   ← limiter + login guard on Redis when REDIS_URL set; no-store hook
    ├── menu/
    │   ├── service.py            ← every write bumps "menu" AFTER its repository call
    │   └── routes.py             ← list route: ETag fingerprint, make_conditional, Cache-Control public/private
    ├── shared/
    │   ├── cache.py              ← gains generation() and bump()
    │   └── rate_limits.py        ← RedisRateLimiter (Lua INCR); both limiters take an optional shared store
    └── jobs/processors.py        ← thumbnail processor bumps "menu" after updating the dish
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ab71447a-b723-47a9-ae93-1bb661c1be19 -->

1. **Bumping before the write.** The stale-read window it opens lasts a whole TTL under the *new* generation. Database first, bump second, always.
2. **Deleting keys with `KEYS`.** Slow, blocking, and racy. Generations make deletion unnecessary: unreachable is deleted for practical purposes.
3. **Quoting the etag yourself.** `set_etag('"abc"')` raises `ValueError`. Pass the bare token; Werkzeug quotes.
4. **Hand-rolling the 304.** `request.if_none_match` parsing has edge cases (weak tags, `*`) that `make_conditional` already handles. Use the framework mechanism, verify it once, move on.
5. **Indexing `ARGV[2]` in the Lua script.** The first argument after the keys is `ARGV[1]`; `[2]` is nil and the counter never expires. Scratch-verified, lesson-learned.
6. **Letting the limits store evict.** `allkeys-lru` on a counter store hands attackers fresh allowances under memory pressure. `noeviction`, and counters that expire themselves.

## Check your understanding
<!-- bite: a25c6a2e-9533-4cdc-983a-5dd6c6970066 -->

Try each one before you open the answer.

1. <!-- q: mcq id="df9c83cc" -->
   Staff change jollof's price. Which keys must be found and deleted to make the change visible at once, under generations?

   - [x] None: `INCR gen:menu` makes every old-generation key unreachable; the next read misses under the new generation and reloads
   - [ ] Every `menu:*` key, found with `KEYS` and deleted one by one
   - [ ] Only `menu:…:dish:1`, plus hope for the lists
   - [ ] All keys in Redis, cache and limits stores alike

   <details><summary>Answer</summary>

   Generations trade deletion for reachability: bumping one counter orphans the whole namespace atomically, and the orphans expire by TTL. Finding keys is the slow, racy path generations exist to avoid.

   </details>

2. <!-- q: open id="3fc3d2de" -->
   Why must the bump come *after* the Postgres write, in that order — what goes wrong reversed?

   <details><summary>Answer</summary>

   Bump first and a request landing in the gap loads the *old* row under the *new* generation and caches it for the full TTL — the fresh price is now hidden by the very mechanism meant to reveal it. Write-first means any load after the bump necessarily reads committed new data.

   </details>

3. <!-- q: exact id="a16deabc" answer="429" -->
   Two web processes share the Redis-backed general limiter (600 per 900 seconds per IP). Combined, one IP's requests reach their 601st inside the window. What status answers that request?

   <details><summary>Answer</summary>

   429: both processes increment the same `rl:general:<ip>` counter in the limits Redis, so the combined count crosses 600 exactly once — unlike the old per-process buckets, where each server would have allowed its own 600. (If the store itself is down the limiter fails open, logged; that window is the accepted trade.)

   </details>

4. <!-- q: mcq id="92873227" -->
   A logged-in staff member's menu response carries which `Cache-Control`, and why?

   - [x] `private, max-age=0, must-revalidate` — staff see more (portions, internal fields), so no shared proxy may reuse it, and the device must revalidate every time
   - [ ] `public, max-age=10` — same as everyone
   - [ ] `no-store` — logged-in responses are never cacheable anywhere
   - [ ] `max-age=600` — staff get the freshest copy longest

   <details><summary>Answer</summary>

   `private` confines reuse to the user's own device, and `max-age=0, must-revalidate` forces the ETag revalidation that makes it cheap. The switch is `g.current_user` presence, set by Authentication 3's hook.

   </details>

5. <!-- q: open id="fa7fe2a6" -->
   The Lua counter is `INCR` then `EXPIRE` only when the count is 1. Why must those two calls be one script instead of two client calls?

   <details><summary>Answer</summary>

   Two calls from two servers interleave: both INCR, either both see "not first" (no expiry ever set — the counter lives forever) or the crash between them leaves a key with no TTL. One script runs atomically on Redis's single thread, so first-hit-and-expiry is indivisible.

   </details>

6. <!-- q: mcq id="4699604e" -->
   What does Flask's `response.make_conditional(request)` do with a matching `If-None-Match`?

   - [x] Rewrites the response to a bodyless 304, keeping the `ETag` header, using Werkzeug's own `if_none_match` comparison
   - [ ] Raises a `NotModified` exception for the error handler
   - [ ] Returns `None` so the view must check again
   - [ ] Strips all headers including `ETag`

   <details><summary>Answer</summary>

   `make_conditional` compares the response etag (set via `set_etag` with the *unquoted* token) against the parsed request header and, on a match, converts the response to 304 with no body. Verified against a real test client: matching tag → 304 empty; wrong tag → 200 full body.

   </details>

## Practice
<!-- bite: cb393bfc-3ea3-4840-9a2e-107cba12309c -->

1. With both Reds running, change a price and watch `gen:menu` in `redis-cli` (6380) increment; the next menu read is fresh with no TTL wait, and the old-generation key is still there, orphaned.
2. Stop the limits Redis, hammer `/auth/login` past five failures, and observe the logged fail-open (and the in-process fallback only if you restart without `REDIS_URL`). Start both containers again.

**Done when** a staff price edit is visible on the very next read, an `If-None-Match` revalidation answers 304 with an empty body, logged-in menu responses are `private`, limits survive a web-process restart (the count is in Redis, not memory), and the app still boots and serves with Redis absent.

## Before moving on
<!-- bite: c3f83af5-d909-4f47-ac4f-6f0be819c941 -->

The cache is prompt (generations), cheap on the wire (ETags), and the limits are shared and restart-proof. Caching is done well enough to stop.

Next, a different kind of shortcut: links people can type, remember, and share — and the discipline that keeps a redirect from becoming an open door.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/046-short-links-1|Short Links 1: Codes, Redirects and Safe Destinations]]. Base-62 codes from a Postgres sequence, exact-host destination checks at the pydantic door, and 302/404/410 chosen on purpose.

## Related
<!-- bite: 75c5b889-1626-4847-9645-87aec4458635 -->

- [[backend/frameworks/flask/05-what-real-products-need/044-caching-1|Previous: Caching with Redis 1]]
- [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]] — the per-process limits this lesson shares

## About this lesson
<!-- bite: 07b07440-54e6-449e-8c97-c5526430270d -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/045-caching-2|Caching with Redis 2]] in Flask idiom (generations bumped after the Postgres write; hand-built ETag via Werkzeug's `set_etag` (unquoted token) + `make_conditional(request)` — both verified against a real client in scratch, including the quoted-token `ValueError` trap; `Cache-Control` public/private from `g.current_user` and a `no-store` after-request hook; shared rate limits via one Lua `INCR`/`EXPIRE` script whose `ARGV[1]` indexing was scratch-verified after the `ARGV[2]` nil failure), and not run as a whole. Verified in scratch while writing on real Redis: shared counts across two limiter instances, login guard blocking at five, generation bump making a price edit visible on the next read, 304 revalidation with empty body, and no-store on `/orders`. Scratch ran on locally-present `redis:7-alpine` + `postgres:16-alpine` (nothing pulled); lessons pin `redis:7` / `postgres:17` (official runs queued in LIVE-RUNS). No routes added; contract pin stays 46.
- **Level:** Intermediate → Advanced. Lesson 45, part 2 of 2 on caching, in [[backend/frameworks/flask/index|Flask]]. Covers generation-based invalidation after the write with TTL backstop, HTTP caching (ETag fingerprinting, `make_conditional`, public/private `Cache-Control`, `no-store` for personal paths), shared Redis rate limits behind the existing hooks with a Lua atomic counter and in-process fallback, and testing poisoned caches, stampedes and revalidation.
