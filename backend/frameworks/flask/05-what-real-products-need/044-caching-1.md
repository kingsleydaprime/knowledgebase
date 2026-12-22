---
id: 671edc22-b0fa-4ce6-bb8a-f8a66ba04ad0
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

**A cache is a copy of an answer kept close at hand, so the next request gets the copy quickly instead of the database working it out again.**

## Before you start
<!-- bite: f3d1825f-eb62-4a65-853d-ad32be34850f -->

You should have reconciled payments from [[backend/frameworks/flask/05-what-real-products-need/043-payments-and-webhooks-5|Payments and Webhooks 5: Reconciling with Paystack Every Morning]], and the menu service from the early lessons. No Redis exists in this subject yet; this lesson starts the first one.

After this lesson you will be able to:

1. Choose what to cache by asking how stale an answer may be, and keep decisions on the database.
2. Run a second Redis for cache copies, with an eviction policy that fits copies that can be re-made.
3. Cache the menu at the service layer with a sync redis-py cache-aside helper — single-flight per process, jittered TTLs, fail-open when Redis is down.

## What a cache is
<!-- bite: 9fc68635-38dd-41ba-984b-d43ef4fe64b0 -->

The menu is read a thousand times for every time it changes, and every read is a Postgres query. So how do we stop asking the database for answers it keeps giving — without ever trusting a cached answer to *decide* anything? **A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago".** The lie is worth telling when the truth is expensive to recompute, changes rarely, and being a few seconds old harms nobody. It is a bad lie when the answer decides something — money, permission, stock for an order being placed *now*.

This is part 1 of 2. Here we choose what to cache, start Redis, and put cache-aside in the menu service at the right layer. Part 2 adds generations for honest invalidation, HTTP caching with `ETag`, and rate limits shared in Redis.

## Where we stopped
<!-- bite: 2afa66de-1f0f-4ac2-8166-55461a3ae382 -->

Payments 5 ended with books that prove themselves every morning. The menu, meanwhile, is queried on every page load, every order screen, every price check — the same handful of dishes, hundreds of times a second at lunch, from Postgres each time. The database can take it, today. The point of this lesson is to stop spending it on answers that were just given.

## Think of it like this
<!-- bite: ed3f07ed-af7a-4846-a621-4e7a12c73035 -->

Mama doesn't re-read the whole menu board for every customer. She glances: the board says jollof, ₦1,500, 3 left — written up when the pot changed. If the board is a minute old, nobody is harmed; the kitchen still counts the actual plates when she cooks. But if she *charged* from the board without checking the pot, a customer could buy the last plate twice.

**Where the picture stops working.** A board is stale until someone rewrites it; a cache entry expires by the clock whether or not anyone touches it. And the board is read by one pair of eyes at a time — a cache is read by every thread in every process at once, which is why the stampede at expiry needs a guard the board never did.

## Terms used in caching
<!-- bite: 13963fee-e41e-47fa-ae54-ef36b26ab434 -->

1. **Cache-aside**: This is the pattern where the code checks the cache first, loads from the database on a miss, and stores the loaded answer for next time. The database stays the truth; the cache is a copy with an expiry.
2. **TTL**: This is "time to live": how many seconds a cached copy may live before it must be reloaded, set in the same command that stores it (`SET key value EX seconds`).
3. **Stampede**: This is the moment a popular entry expires and every waiting request misses at once, stampeding the database with identical queries. Single-flight loading (one thread loads, the rest wait for its answer) is the guard.
4. **Eviction**: This is Redis deleting keys to stay within its memory limit. The policy matters: a cache should evict the least-recently-used copies; a store of counters must never evict at all (part 2 starts that second store).

## Step 1: what to cache, and how stale is OK
<!-- bite: eb115158-5a76-4c6f-bba9-f2f035bd6570 -->

A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago". So the question for each thing is: **how old an answer can we live with?**

| Data | Read often? | Changes | Can be stale for | Cache? |
|---|---|---|---|---|
| Dish names, prices, photos | Very | A few times a day | Seconds, if edits clear it | Yes |
| `portions_left` | Very | Every order | ~10 seconds | Yes, with a short TTL |
| One customer's orders | A little | Often | Not at all | No |
| An order's payment status | Sometimes | Once | Not at all | No |
| The OpenAPI spec | Rarely | Every deploy | Until the next deploy | In memory, not Redis |

The tricky one is `portions_left`. It changes every time someone orders. If the cache says "3 left" when really there's 1, is that dangerous?

No, and the reason is important. **The cache can show an old number; the order can't use one.** Placing an order runs Data with PostgreSQL 3's conditional `UPDATE … WHERE portions_left >= %s` on the real database. If the cached menu said 3 and there's really 1, Ada's order for 2 is refused correctly, with "not enough portions". The cache is for *looking*, the database is for *deciding*. Never let a cached value make a decision that matters, like "is this allowed" or "is there enough".

So: cache the menu, with a short TTL (10 seconds), and clear it straight away when staff edit a dish (part 2's generations make "clear" precise). Orders aren't cached at all.

## Step 2: a second Redis, for the cache
<!-- bite: 9e67ab5e-6fb2-46e1-ad7e-d6cb74172d72 -->

Rate-limit counters and anything the app cannot afford to lose need a store that never throws data away to make room. A cache is the opposite: when it's full it *should* throw away the least-used copies; they can always be worked out again.

One Redis server has one eviction policy. So the cache gets its own:

```bash
docker run -d --name mama-put-cache -p 6380:6379 redis:7 \
  redis-server --maxmemory 128mb --maxmemory-policy allkeys-lru --save ""
```

1. **`--maxmemory 128mb`**: never use more than this.
2. **`--maxmemory-policy allkeys-lru`**: when full, delete the **l**east **r**ecently **u**sed keys.
3. **`--save ""`**: don't write to disk. If the cache restarts empty, that's fine; it fills up again in a few seconds.

In `.env`:

```text
CACHE_REDIS_URL=redis://localhost:6380
```

That's the general rule: **keep things you can't lose apart from things you can.** Counters and tickets in one Redis (part 2 starts it); cached copies in another.

## Step 3: a cache-aside helper on sync redis-py
<!-- bite: c1e24813-15d5-4614-be4c-247cc526497a -->

One design decision first, because Python forces it and TypeScript didn't. Our repositories return row-shaped dicts already (psycopg `dict_row` in Postgres, plain dicts in memory), which is lucky: JSON can store those directly, and a value read back from Redis arrives as the same dicts. So the cache stores **row dicts**, and both paths — hit or miss — hand the service the same shapes. (Had the repositories returned dataclasses, the service would convert on both paths; here the dicts *are* the repository's currency.)

`app/shared/cache.py`. The client is redis-py's **sync** client — this subject is threaded, not async, so there is no event loop to suspend, and redis-py's sync `Redis` is thread-safe (it is a connection pool under one façade). It is built in the composition root beside the pool and injected, the same lifetime rule as the Paystack `httpx` client in Payments and Webhooks 1:

```bash
uv add redis
```

```python
import json
import random
import threading

import redis


class RedisCache:
    """Sync cache-aside: fail-open reads, one load per key per process."""

    def __init__(self, client):
        self._client = client
        self._in_flight: dict[str, threading.Event] = {}
        self._lock = threading.Lock()

    def _read(self, key: str) -> str | None:
        try:
            return self._client.get(key)
        except redis.RedisError as err:
            print(f"cache read failed, using the database: {key} {err}")
            return None

    def get_or_load(self, key: str, ttl_seconds: int, load, ttl_for=None):
        hit = self._read(key)
        if hit is not None:
            return json.loads(hit)

        with self._lock:
            done = self._in_flight.get(key)
            if done is None:
                done = threading.Event()
                self._in_flight[key] = done
                owner = True
            else:
                owner = False

        if not owner:
            done.wait()
            hit = self._read(key)
            if hit is not None:
                return json.loads(hit)
            return load()          # the owner failed to store; load without caching

        try:
            value = load()
            ttl = ttl_for(value) if ttl_for is not None else ttl_seconds
            jitter = random.randint(0, max(1, ttl // 10))
            try:
                self._client.set(key, json.dumps(value), ex=ttl + jitter)
            except redis.RedisError:
                pass               # a failed write only means: no copy this time
            return value
        finally:
            with self._lock:
                self._in_flight.pop(key, None)
            done.set()
```

And in the composition root (`app/main.py`), beside the pool — built once, never global; the client needs no explicit close ritual here because it holds no dedicated connection of its own (the pool inside it closes with the process, like every sync resource in this subject):

```python
    cache_url = os.environ.get("CACHE_REDIS_URL")
    cache = create_redis_cache(cache_url) if cache_url else InMemoryCache()
```

```python
def create_redis_cache(url: str) -> RedisCache:
    client = redis.from_url(
        url,
        decode_responses=True,          # str in, str out — no bytes to decode by hand
        socket_timeout=0.2,             # a cache that's slow is worse than no cache
        socket_connect_timeout=0.2,
        retry_on_timeout=False,
    )
    return RedisCache(client)
```

Three protections are built in, each for a real failure.

**1. Redis down means slower, not broken.** If a read fails, `_read` logs it and returns `None`, which counts as a miss, so we go to Postgres. If a write fails, we ignore it. `socket_timeout=0.2` means a struggling Redis costs at most 200 ms, not a hung request. A cache must **fail open**: the app works without it, just slower. (Contrast the limits/tickets store in part 2, which must *not* fail open silently: shared counters that quietly become per-process are a limit nobody chose.)

**2. A stampede becomes one query.** Picture 12:30. The menu's copy expires. In the next moments, 200 requests miss — on 200 threads. Without care, that's 200 identical queries hitting Postgres at once, at its busiest moment. `_in_flight` maps keys to `threading.Event`s under a lock: the first thread registers itself as owner and loads; the next 199 find the event, wait on it, then re-read the cache and take the stored copy. One query instead of 200. (This is per process. With three servers, at most three queries, which is fine. And note the thread-safety requirement the async version didn't have: the check-and-register happens under `self._lock`, because between two threads there is no "no await in between" to lean on.)

**3. Jitter spreads out expiry.** If you cache 50 things at the same moment with the same TTL, they all expire at the same moment too, and you get 50 misses together. A random extra second or so spreads them out.

## Seeing cache-aside
<!-- bite: 33f5cda2-56f8-44df-bf0b-13debefdf118 -->

The helper from this step as a picture, including the day Redis goes down.

![Cache-aside for the menu, sync redis-py: the menu service asks get_or_load with a 10-second TTL; a hit returns the copy in about a millisecond; on a miss one thread per process loads from Postgres while the others wait on its threading.Event under a lock, then stores with SET EX 10 plus jitter; if the cache Redis is down, after a 200 ms socket timeout the read fails open to Postgres](../../../images/fl-cache-aside.svg)

## Step 4: cache at the right layer
<!-- bite: 57424814-f5de-4101-8348-65a2d22219cf -->

Where does the cache go? Not around the whole HTTP response. Remember who sees what: staff see `portions_left` and internal fields customers don't (Authorization 2), and v1 and v2 have different shapes (Versioning 1). Cache whole responses, and one day a staff member's response lands in the cache and every customer sees it.

So we cache the **data**, in the menu service, and let the presenters (which know about versions and roles) run *after* the cache, on every request:

```text
request → route → presenter(v2, actor) ← menu service → cache → repository → Postgres
                                          ↑ cached here: the same rows for everyone
```

In `app/menu/service.py`:

```python
import hashlib
import json

MENU_TTL = 10


def _key_for(generation: int, query) -> str:
    raw = json.dumps(query.model_dump(), sort_keys=True)
    digest = hashlib.sha256(raw.encode()).hexdigest()[:16]
    return f"menu:{generation}:list:{digest}"


def list(self, options):
    if self._cache is None:
        return self._menu_repository.list(options)
    generation = self._cache.generation("menu")

    def load():
        items, total = self._menu_repository.list(options)
        return {"items": items, "total": total}

    cached = self._cache.get_or_load(
        _key_for(generation, options), MENU_TTL, load)
    return cached["items"], cached["total"]
```

(`generation` and the `bump` calls on writes arrive in part 2; until then the generation is part of the key shape but stays 0, and TTL expiry alone keeps the menu honest. The single-dish `get` caches the same way under `menu:<gen>:dish:<id>`.)

`options` is the validated listing query from Listing 1 and 2: page or cursor, filters, search, sort. Each different query is a different answer, so each gets its own key. Turning the whole validated query into a short hash keeps keys a sensible length. And because `options` has already passed Pydantic validation, there's a limited set of shapes. Never build cache keys from raw, unvalidated input: an attacker sending a million random query strings fills your cache with a million useless keys and pushes out the useful ones.

What isn't cached: nothing about *who* is asking goes in the key, and nothing about who is asking comes out of the repository. If a query ever depended on the actor (say, "dishes I've favourited"), it would either include the user id in the key or, better, not be cached in this shared way at all.

This lesson adds no routes, so the OpenAPI contract pin stays at **46**.

## The Python in this lesson
<!-- bite: a6137d76-2804-49c7-b680-b4eb0cdec0e3 -->

1. **`redis.from_url(url, decode_responses=True, ...)`**: One sync client façade over a thread-safe connection pool. Every command blocks the calling thread briefly; with `socket_timeout=0.2` that block is bounded, which is what makes fail-open real.
2. **`threading.Event` registered under a lock**: The sync single-flight. The lock makes check-and-register atomic across threads (the async version leaned on "no await between"); the event is what the other threads wait on, and `done.set()` in `finally` wakes them even when the load raised.
3. **`ex=ttl + jitter`**: redis-py's spelling of `SET key value EX seconds` — the TTL rides in the same command, so a key can never exist without one.
4. **`json.loads(hit)`**: The round trip that forces the row-dicts design: Redis stores text, so only JSON-shaped values can live there. Our repositories already speak dicts, so the cache fits without a conversion layer.
5. **`except redis.RedisError` around reads and writes separately**: A failed read becomes a miss; a failed write becomes "no copy this time". Neither may break the request — that asymmetry *is* fail-open.

## Your project so far
<!-- bite: f4471536-ab4d-448d-b8da-f22d45f1bccd -->

```text
mama-put/
├── worker.py                     ← thumbnail processor bumps the menu generation (part 2)
└── app/
    ├── main.py                   ← cache built beside the pool (Redis when CACHE_REDIS_URL set, else in-memory)
    ├── menu/service.py           ← list/get through cache-aside; writes bump in part 2
    └── shared/
        └── cache.py              ← NEW: RedisCache (sync, single-flight) + InMemoryCache
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 00ff3682-e02f-4b74-88ce-9576a4bfef83 -->

1. **Caching decisions.** A cached `portions_left` may *display* stale; placing an order must still ask Postgres's conditional `UPDATE`. Cache for looking, never for deciding.
2. **Caching whole HTTP responses.** Staff and customer shapes differ, and v1/v2 differ. Cache rows below the presenter, or one day everyone sees the staff view.
3. **Keys from raw input.** Unvalidated query strings are unbounded: a million variants fill the cache with junk. Hash the *validated* query.
4. **No TTL.** A key without `EX` lives forever, and "forever" outlives every invalidation you later invent. TTL always, invalidation in part 2 on top.
5. **Failing closed.** A cache that 500s when Redis dies has coupled your uptime to an optional copy. Timeout short, log it, fall through.
6. **Single-flight without a lock (threaded edition).** Check-then-register across threads without holding the lock lets two threads both become owners. The lock is the algorithm.

## Check your understanding
<!-- bite: d9b86b81-b7fe-481f-8495-3c3ed73ff132 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7b345e4a" -->
   The cached menu says 3 portions of jollof remain; Postgres says 1. Ada orders 2. What happens, and why is the cache not the bug?

   - [x] The order is refused "not enough portions": placing runs the conditional `UPDATE … WHERE portions_left >= quantity` against Postgres, which is the decider — the cache only ever *displays*
   - [ ] The order succeeds twice over because the cache said 3
   - [ ] The cache is consulted first and wins
   - [ ] Postgres is updated from the cached number

   <details><summary>Answer</summary>

   The cache can be stale for looking; the conditional update is the only writer that matters and it reads the real row. A wrong *display* costs a refused order Ada can simply reduce; a wrong *decision* would oversell stock.

   </details>

2. <!-- q: open id="d239d80d" -->
   The menu entry expires at 12:30 with 200 requests in flight. Walk through what the single-flight guard does, thread by thread.

   <details><summary>Answer</summary>

   All 200 threads miss the `GET`. Under the lock, the first registers its `threading.Event` and becomes owner; the other 199 find the event and wait on it. The owner runs the one Postgres query, stores the rows with `SET EX 10+jitter`, and sets the event in `finally`; the waiters wake, re-read the cache, and take the stored copy. One load instead of 200 — per process.

   </details>

3. <!-- q: exact id="83364059" answer="10" -->
   The menu TTL is 10 seconds, plus jitter of up to a tenth of the TTL. What is the longest a cached menu copy can live, in seconds?

   <details><summary>Answer</summary>

   11 seconds: `ttl + random.randint(0, ttl // 10)` — the jitter only ever *extends* towards 11, spreading expiries instead of aligning them.

   </details>

4. <!-- q: mcq id="ccdee807" -->
   Why does the cache Redis use `allkeys-lru` while part 2's limits Redis will use `noeviction`?

   - [x] Cache copies are re-derivable, so evicting the least-recently-used under pressure is harmless; a rate-limit counter evicted for an attacker is a fresh allowance, so that store must refuse new keys instead of deleting old ones
   - [ ] LRU is faster than noeviction
   - [ ] `noeviction` is the default and LRU needs opting into
   - [ ] They are interchangeable; the policies are flavour

   <details><summary>Answer</summary>

   One server, one policy — hence two servers. Eviction policy is a statement about what losing a key costs: a re-load, or a reset security counter.

   </details>

5. <!-- q: open id="9d268d04" -->
   Redis is down entirely (connection refused) on a busy lunch. What does a menu request do, step by step, and what does the customer see?

   <details><summary>Answer</summary>

   `get` raises `RedisError` (fast, connection refused — or after the 0.2s timeout if it hangs), `_read` logs and returns `None`, the service treats it as a miss and queries Postgres exactly as it did before caching existed, and the failed `SET` is swallowed. The customer sees a normal, slightly slower menu. Fail-open is the contract.

   </details>

6. <!-- q: mcq id="8b1fde80" -->
   Why is the cache key built from the *validated* query object, hashed — never from the raw query string?

   - [x] Raw input is unbounded: an attacker can mint unlimited distinct keys and flush the useful ones; the validated model has a limited set of shapes, and hashing keeps keys short
   - [ ] Raw strings may contain spaces that Redis rejects
   - [ ] Validation is faster than hashing
   - [ ] The presenter needs the model later anyway

   <details><summary>Answer</summary>

   Cache keys are an attack surface: distinct raw strings are distinct entries. Hashing the validated `model_dump()` bounds the keyspace to shapes the API actually serves, at a fixed short length.

   </details>

## Practice
<!-- bite: baa0d679-7b50-450b-8f2c-b9bce3e4b749 -->

1. Run `redis-cli -p 6380`, `GET /v2/menu` twice, and watch the second request arrive without a Postgres query in the logs. Then `DEL` the key (or restart the cache container) and watch the next request reload.
2. Stop the cache container (`docker stop mama-put-cache`), load the menu, and confirm it still answers 200 — slower, logged, unbroken. Start it again.

**Done when** repeated menu reads come from Redis (one Postgres load per TTL window), 20 concurrent first-reads cause exactly one load, the app survives the cache container being stopped, and a staff price edit is visible within the TTL.

## Before moving on
<!-- bite: 2a3ab07f-f342-4f33-bfad-280db8d09fbb -->

The menu is cached below the presenter, single-flighted across threads, and honest about Redis being optional. What it isn't yet is *prompt*: a staff edit waits out the TTL before customers see it, phones re-ask the server for bytes they already hold, and rate limits still reset when a server restarts.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/045-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]. Generations for instant invalidation, `ETag`/`Cache-Control` on the menu, and rate limits that survive restarts in the second Redis.

## Related
<!-- bite: 10ef3478-24fe-44fe-9282-686af1022f9f -->

- [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]] — the per-process rate limits this arc shares at last in part 2
- [[backend/frameworks/flask/05-what-real-products-need/043-payments-and-webhooks-5|Previous: Payments and Webhooks 5]]

## About this lesson
<!-- bite: a0a5ab77-36b4-4242-85b4-033afec7c71a -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1]] in Flask idiom (sync redis-py client — thread-safe pool, `decode_responses`, 0.2s socket timeouts — with lock + `threading.Event` single-flight replacing the async task guard, verified in scratch: 20 concurrent loads ran the loader once, a raising client fell through to the loader and logged, and the real menu served a generation-bumped price change through a live Redis), and not run as a whole. Scratch ran on locally-present `redis:7-alpine` + `postgres:16-alpine` (nothing pulled); lessons pin `redis:7` / `postgres:17` (official runs queued in LIVE-RUNS). No routes added; contract pin stays 46.
- **Level:** Intermediate → Advanced. Lesson 44, part 1 of 2 on caching, in [[backend/frameworks/flask/index|Flask]]. Covers choosing what to cache by tolerable staleness, a dedicated allkeys-lru cache Redis, a sync redis-py cache-aside helper with fail-open reads, thread single-flight and TTL jitter, and caching rows below the presenter keyed by the validated query.
