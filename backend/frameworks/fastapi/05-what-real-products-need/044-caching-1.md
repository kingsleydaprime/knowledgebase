---
id: fe00153e-fcb5-47d6-ac9f-093818aa9ad7
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

**A cache is a place where you keep a copy of an answer you've already worked out, so the next person who asks the same question gets the copy, quickly, instead of you working it out again.**

## Before you start
<!-- bite: d9589f70-e646-44a0-98c5-2b1fd5585794 -->

You should have the Postgres job queue and worker from [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]], the menu service from [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], and presenters from [[backend/frameworks/fastapi/03-designing-the-api-properly/021-versioning-1|Versioning 1]].

After this lesson you will be able to:

1. Decide what's worth caching, and how stale each thing is allowed to be.
2. Run a second Redis set up for caching, and say why it can't share settings with stores that must not evict.
3. Write a cache-aside helper on an async redis-py client that stops stampedes and keeps working when Redis is down, and cache the menu data below the presenter.

## What a cache is
<!-- bite: 10ff0014-f9c2-4520-9d2d-15f8521852d3 -->

Hundreds of phones ask for the same menu every minute at lunch, and Mama changes it twice a day. So why ask Postgres every time, and where should a saved copy of the answer live? Mama Put's menu is asked for hundreds of times a minute at lunch, and it changes a few times a day. Asking Postgres every single time is like Mama walking to the market to check prices for every customer, when she could just write them on a board.

This is part 1 of 2. Here we choose what to cache, start the cache Redis, write the helper and cache the menu. Part 2 keeps the cache honest when the menu changes, adds HTTP caching, and shares the rate limits.

## Where we stopped
<!-- bite: 24a3647b-51eb-4137-96ea-8a98eb44690b -->

Count the menu requests. Every phone that opens the app asks for `GET /v2/menu`. Each time, Postgres reads the dishes, counts them for `meta.total`, sorts them, and we turn them into JSON. At 12:30, with a few hundred customers looking, that's the same query, with the same answer, hundreds of times a minute.

Postgres can handle it today. But it's work for nothing, it makes every other query (placing orders, which matter more) wait in line behind it, and the day Mama is featured on a food blog, it won't handle it.

## Think of it like this
<!-- bite: 14398d88-f35e-4c43-93b8-c61c33652fbb -->

Ada asks Mama "how much is jollof?". Mama checks her notebook: ₦1,500. Bayo asks the same. Mama checks the notebook again. Then Chidi.

So Mama writes the prices on a board by the counter. Now nobody asks her; they read the board.

But when Mama changes the price of jollof, she must remember to change the board. If she forgets, the board lies.

The board is the cache. Rubbing it out and writing it again is **invalidation**, and forgetting to do that is the bug every cache has at least once.

**Where the picture stops working.** Mama's board shows one thing for everyone. Our cache must be careful when different people should see different answers (staff see more than customers). Copy the wrong person's answer, and Ada sees things only staff should.

## Terms used in caching
<!-- bite: 423cf705-4999-4931-ae9c-c6e566324c82 -->

1. **Cache hit** and **cache miss**: A hit means the answer was in the cache. A miss means it wasn't, so we work it out and usually store it.
2. **TTL (time to live)**: This is how long a cached copy is kept before Redis deletes it by itself.
3. **Stale**: A cached copy is stale when the real answer has changed but the copy hasn't.
4. **Cache-aside**: This is the most common way to cache: look in the cache; on a miss, read the database, store the result in the cache, return it. The app manages the cache; the database doesn't know it exists.
5. **Stampede**: This is when a popular cached copy expires and many requests miss at the same moment, all running the same expensive query together.
6. **Eviction**: This is Redis deleting keys to make room when its memory is full.

## Step 1: what to cache, and how stale is OK
<!-- bite: c3cfb8f8-9644-453c-b1b3-bbf685aeeed5 -->

A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago". So the question for each thing is: **how old an answer can we live with?**

| Data | Read often? | Changes | Can be stale for | Cache? |
|---|---|---|---|---|
| Dish names, prices, photos | Very | A few times a day | Seconds, if edits clear it | Yes |
| `portions_left` | Very | Every order | ~10 seconds | Yes, with a short TTL |
| One customer's orders | A little | Often | Not at all | No |
| An order's payment status | Sometimes | Once | Not at all | No |
| The OpenAPI spec | Rarely | Every deploy | Until the next deploy | In memory, not Redis |

The tricky one is `portions_left`. It changes every time someone orders. If the cache says "3 left" when really there's 1, is that dangerous?

No, and the reason is important. **The cache can show an old number; the order can't use one.** Placing an order runs Data with PostgreSQL 3's conditional `UPDATE ... WHERE portions_left >= $2` on the real database. If the cached menu said 3 and there's really 1, Ada's order for 2 is refused correctly, with "not enough portions". The cache is for *looking*, the database is for *deciding*. Never let a cached value make a decision that matters, like "is this allowed" or "is there enough".

So: cache the menu, with a short TTL (10 seconds), and clear it straight away when staff edit a dish. Orders aren't cached at all.

## Step 2: a second Redis, for the cache
<!-- bite: bff01529-47c0-4c1e-a1f4-8f8b3152b885 -->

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

## Step 3: a cache-aside helper on redis-py async
<!-- bite: 66c415cc-eaba-45dc-8ec5-4df7abe0a9d6 -->

One design decision first, because Python forces it and TypeScript didn't. Our repositories return dataclasses (`Dish`, `Order`). JSON can't store a dataclass, and a value read back from Redis arrives as plain dicts. So the cache stores **row-shaped dicts**, and the service converts to dataclasses on both paths — hit or miss, the caller gets the same types. `to_dish` already exists in the repositories; the in-memory equivalents get one too.

`app/shared/cache.py`. The client is redis-py's async API (`redis.asyncio`), built in the lifespan beside the pool and injected — the same lifetime rule as the Paystack `httpx` client in Payments and Webhooks 1:

```bash
uv add redis
```

```python
import asyncio
import json
import random

import redis.asyncio as redis


class RedisCache:
    def __init__(self, client: redis.Redis):
        self._client = client
        self._in_flight: dict[str, asyncio.Task] = {}

    async def _read(self, key: str) -> str | None:
        try:
            return await self._client.get(key)
        except redis.RedisError as err:
            print(f"cache read failed, using the database: {key} {err}")
            return None

    async def get_or_load(self, key: str, ttl_seconds: int, load, ttl_for=None):
        hit = await self._read(key)
        if hit is not None:
            return json.loads(hit)

        # Someone in THIS process is already loading it? Await the same task.
        # (No await between the dict lookup and the insert, so two coroutines
        # on this event loop cannot both pass this point.)
        pending = self._in_flight.get(key)
        if pending is not None:
            return await pending

        async def load_and_store():
            try:
                value = await load()
                ttl = ttl_for(value) if ttl_for is not None else ttl_seconds
                jitter = random.randint(0, max(1, ttl // 10))
                try:
                    await self._client.set(key, json.dumps(value), ex=ttl + jitter)
                except redis.RedisError:
                    pass                      # a failed write only means: no copy this time
                return value
            finally:
                self._in_flight.pop(key, None)

        task = asyncio.ensure_future(load_and_store())
        self._in_flight[key] = task
        return await task
```

And in the lifespan (`app/factory.py`), beside the pool — built once, closed at shutdown, never global:

```python
cache_client = redis.from_url(
    os.environ["CACHE_REDIS_URL"],
    decode_responses=True,          # keys and values come back as str, not bytes
    socket_timeout=0.2,             # a cache that's slow is worse than no cache
    socket_connect_timeout=0.2,
    retry_on_timeout=False,
)
cache = RedisCache(cache_client)
app.state.cache = cache
# ...yield...
await cache_client.aclose()
```

Three protections are built in, each for a real failure.

**1. Redis down means slower, not broken.** If a read fails, `_read` logs it and returns `None`, which counts as a miss, so we go to Postgres. If a write fails, we ignore it. `socket_timeout=0.2` means a struggling Redis costs at most 200 ms, not a hung request. A cache must **fail open**: the app works without it, just slower. (Contrast the limits/tickets store in part 2, which must *not* fail open silently: shared counters that quietly become per-process are a limit nobody chose.)

**2. A stampede becomes one query.** Picture 12:30. The menu's copy expires. In the next moments, 200 requests miss. Without care, that's 200 identical queries hitting Postgres at once, at its busiest moment. `_in_flight` maps keys to load tasks: the first request starts the load and stores its task; the next 199 find the task and await the same answer. One query instead of 200. (This is per process. With three servers, at most three queries, which is fine.)

**3. Jitter spreads out expiry.** If you cache 50 things at the same moment with the same TTL, they all expire at the same moment too, and you get 50 misses together. A random extra second or so spreads them out.

## Seeing cache-aside
<!-- bite: c136b414-0460-4079-9c19-4fe415e3f3fc -->

The helper from this step as a picture, including the day Redis goes down.

![Cache-aside for the menu: the menu service asks cache.get_or_load with a 10-second TTL; a hit returns the copy in about a millisecond; on a miss one load per process reads Postgres while the others await the same asyncio task, then stores the answer with SET EX 10 plus jitter; if the cache Redis is down, after a 200 ms redis-py timeout the read falls through to Postgres](../../../images/fa-cache-aside.svg)

## Step 4: cache at the right layer
<!-- bite: 35946cfe-815d-4313-9de1-66e547a54cd1 -->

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


async def list(self, query) -> list[Dish]:
    generation = await self._cache.generation("menu")
    rows = await self._cache.get_or_load(
        _key_for(generation, query), MENU_TTL,
        lambda: self._repo.list_dicts(query),
    )
    return [to_dish(row) for row in rows]
```

(`generation` and the `bump` calls on writes arrive in part 2; until then the generation is part of the key shape but stays 0, and TTL expiry alone keeps the menu honest.)

`query` is the validated listing query from Listing 1 and 2: page or cursor, filters, search, sort. Each different query is a different answer, so each gets its own key. Turning the whole validated query into a short hash keeps keys a sensible length. And because `query` has already passed Pydantic validation, there's a limited set of shapes. Never build cache keys from raw, unvalidated input: an attacker sending a million random query strings fills your cache with a million useless keys and pushes out the useful ones.

What isn't cached: nothing about *who* is asking goes in the key, and nothing about who is asking comes out of the repository. If a query ever depended on the actor (say, "dishes I've favourited"), it would either include the user id in the key or, better, not be cached in this shared way at all.

This lesson adds no routes, so the OpenAPI contract pin stays at **85**.

## The Python in this lesson
<!-- bite: b56684ac-129c-4617-82c0-fbe2a01024c9 -->

1. **`redis.asyncio` + `await client.get(key)`**: redis-py's async client. Every command is a coroutine, so cache reads suspend the coroutine, not the event loop, while Redis answers.
2. **`asyncio.ensure_future(load_and_store())`**: Schedules the loader as a task and hands back a handle *before* it finishes — the handle is what the other 199 requests await. This is the single-flight trick in asyncio spelling.
3. **`dict` membership with no `await` between check and insert**: In one event loop, code between awaits runs atomically with respect to other coroutines. The stampede guard relies on exactly that gap being empty.
4. **`json.loads(hit)` / `json.dumps(value)`**: The round trip that forces the row-dicts design: Redis stores text, so only JSON-shaped values can live there, and dataclasses must be rebuilt after a hit.
5. **`ex=ttl + jitter`**: redis-py's spelling of `SET key value EX seconds` — the TTL rides in the same command, so a key can never exist without one.

## Your project so far
<!-- bite: 86a1167b-82a3-43f5-9c71-35c95dfe9e00 -->

```text
mama-put/
├── .env · .env.example           ← NEW settings: CACHE_REDIS_URL (port 6380)
├── app/
│   ├── factory.py                ← lifespan builds the cache client, closes it at shutdown
│   ├── menu/
│   │   └── service.py            ← list goes through cache.get_or_load (row dicts, then to_dish)
│   └── shared/
│       └── cache.py              ← NEW: RedisCache (fail open, single-flight, jitter)
└── openapi.json                  ← unchanged: 85 operations
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 9333eafe-9b79-4808-acda-53c8ccc2749d -->

1. **Caching whole responses that depend on who's asking.** Staff data reaches customers. Cache the shared data and present it per request.
2. **Letting a cached value make a decision.** "Cache says 3 portions, so allow it." The database decides; the cache only shows.
3. **No TTL.** If one invalidation is ever missed, the data is wrong forever.
4. **A cache that breaks the app when it's down.** Short timeouts, catch `RedisError`, fall through to the database.
5. **Cache and counters in the same Redis.** One eviction policy can't suit both: copies may always be evicted, counters must not.
6. **Cache keys from raw input.** Validate first, or attackers fill your cache with junk.

## Check your understanding
<!-- bite: 745ad72b-263c-4d67-a869-612ba9162169 -->

Try each one before you open the answer.

1. <!-- q: open id="f0416cff" -->
   The cache says jollof has 2 portions left; really it has 0. Ada orders 1. What happens, and why is it safe?

   <details><summary>Answer</summary>

   She sees "2 left" and orders, and the conditional `UPDATE` on the real `portions_left` finds 0 and updates nothing, so she gets `not-enough-portions`. The cache only affected what she *saw*, never what was *allowed*.

   </details>

2. <!-- q: mcq id="92fb0920" -->
   Why does the cache need a separate Redis from the counters/tickets store?

   - [x] Counters must never be evicted; a cache should throw old copies away when full
   - [ ] Redis can only hold one kind of data
   - [ ] The cache needs more security
   - [ ] Two Redis servers are faster than one

   <details><summary>Answer</summary>

   A shared counter must not lose its count to eviction (an attacker's counter evicted means fresh guesses); a cache should evict the least-used copies (`allkeys-lru`). One Redis server has one eviction policy.

   </details>

3. <!-- q: exact id="63bdbafb" answer="3" accept="three" -->
   300 requests miss the menu key at the same moment, spread evenly over 3 servers. With the single-flight `_in_flight` map, at most how many Postgres queries run?

   <details><summary>Answer</summary>

   At most 3: one per server. The other 297 await their server's single load task.

   </details>

4. <!-- q: open id="f76154e0" -->
   The cache Redis goes down at 12:30. What do customers notice?

   <details><summary>Answer</summary>

   Almost nothing, maybe slightly slower menus. Reads fail within 200 ms and fall through to Postgres; writes are ignored. Postgres gets busier, which is worth an alert.

   </details>

5. <!-- q: mcq id="99074658" -->
   Why cache the dishes *below* the presenter, not the whole HTTP response?

   - [x] Different viewers and versions see the same dishes differently, so only the shared data is safe to share
   - [ ] Responses are too big for Redis
   - [ ] FastAPI can't cache responses
   - [ ] It makes the TTL longer

   <details><summary>Answer</summary>

   Staff see fields customers don't, and v1 and v2 show dishes differently. Cache the shared rows, and present them per request.

   </details>

## Practice
<!-- bite: ba1b564e-8d66-4ca5-bb60-2ef3fa095bba -->

1. Write `MemoryCache`: the same `get_or_load` over a plain `dict`, with the same fail-open behaviour replaced by "always miss", for tests.
2. Run `GET /v2/menu` 50 times in a row with Postgres statement logging on (`log_statement = 'all'`).

**Done when** the menu query appears in the Postgres log at most once every 10 seconds, and stopping the cache container (`docker stop`) leaves `GET /v2/menu` working.

## Before moving on
<!-- bite: 5f932e69-3a47-4274-af61-d41e04ca6429 -->

The menu now comes from memory in about a millisecond, doesn't stampede at lunch, and survives the cache dying.

But when Mama changes the price of jollof, customers see the old price for up to 10 seconds, and phones still ask for the menu every time they open the app.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/045-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]. Generations that make an edit show at once, `Cache-Control` and `ETag` so phones don't even ask, and rate limits shared between servers.

## Related
<!-- bite: 81ebf13a-e425-4bec-afa5-acfd006f4c01 -->

- [[backend/09-caching/index|Caching]] — cache strategies in any framework
- [[backend/frameworks/fastapi/05-what-real-products-need/043-payments-and-webhooks-5|Previous: Payments and Webhooks 5]]
- [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]] — why one store must never evict, and this one must

## About this lesson
<!-- bite: 71104e48-c9dc-4932-a3bb-1df478e29552 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1]] in FastAPI/redis-py idiom, and not run. Adaptations pinned: the cache client is redis-py's `redis.asyncio` client built in the lifespan and injected (`decode_responses=True`, 0.2 s socket timeouts, closed with `aclose()` at shutdown — never a module-global client); single-flight is an `asyncio.Task` registry, not a promise map; values cached are row-shaped dicts because JSON cannot hold the repositories' dataclasses, with `to_dish` applied after both hit and miss. In this subject the jobs queue is Postgres, so the "never evict" counterpart store (limits/tickets) is started fresh in part 2 rather than reused. No routes added: contract pin stays 85. Live-check risks: redis-py async exception classes (`redis.RedisError` base) and `socket_timeout` behaviour in the installed version, `get_or_load` generic-type erasure on hits (asserted by the menu walk), and single-flight correctness under true task cancellation of the first loader.
- **Level:** Advanced. Lesson 44, part 1 of 2 on caching, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers what to cache and how stale is fine, a second Redis with `allkeys-lru`, a cache-aside helper on redis-py async that fails open with single-flight task loads and TTL jitter, and caching below the presenter.
