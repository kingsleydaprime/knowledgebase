---
id: d981582e-1d14-4881-949f-081b795ee76d
---

# Short Links 2: Hot Links, Click Counts and Many Servers

**A hot key is one cache key that gets a large share of all the traffic at once.**

## Before you start
<!-- bite: 9c39a2d0-d2e0-4a9c-bcb3-3a2827206ed2 -->

You should have short links from [[backend/frameworks/fastapi/05-what-real-products-need/046-short-links-1|Short Links 1]] and `get_or_load` from [[backend/frameworks/fastapi/05-what-real-products-need/044-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Put a small cache inside each server in front of Redis, and say how stale it can be.
2. Cache "there's no such code" too, so made-up codes don't reach the database.
3. Count clicks in memory and write them once a second from a flush loop, knowing exactly what a crash can lose.

## What a hot key is
<!-- bite: 373537cb-45fd-4e5f-951b-5e4e6eeae90c -->

At 12:00 Mama's promo SMS reaches 20,000 phones. For the next few minutes, one short link gets 300 clicks a second, and every one of them waits for the same row in Postgres. How do we make the most popular link the cheapest one to serve? **A cache spreads load across many keys, but one key lives in one place, so a hot key makes one Redis (or one Postgres row) do all the work.** Today's promo link is Mama Put's hot key: most clicks at noon are for one code.

This is part 2 of 2. Part 1 made codes and redirects. Here we make the hot link cheap, from three servers, and count its clicks without a queue at one row.

## Where we stopped
<!-- bite: c93c6d4f-f213-40db-81b4-95b313d5989d -->

Each redirect runs one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1 RETURNING url, expires_at, disabled_at
```

It's correct, and for a quiet link it's fine. At 300 a second on one link, two things go wrong:

1. **They queue.** An `UPDATE` locks its row until it commits. Three hundred updates of one row a second take turns, one at a time, and every redirect waits for the ones before it.
2. **They pile up.** Postgres never changes a row in place; each `UPDATE` writes a new copy and leaves the old one for the cleaner (`VACUUM`, from Indexes 3). 300 copies a second of one row is a lot of rubbish for one number.

The two jobs, finding the address and counting the click, need different fixes. Finding gets a cache. Counting gets written behind.

## Think of it like this
<!-- bite: 6127f79a-1470-4a74-b3ec-73047e6d3e6e -->

When the December promo starts, Mama doesn't walk to her book for every customer asking "where's the promo?". She writes it on a card and gives one card to each of her three helpers at the counter. They answer from the card. Every half hour, each helper checks the card against the book.

And she doesn't write each sale in the book as it happens. Each helper keeps a tally on a scrap of paper, and every few minutes adds the tally to the book in one line.

**Where the picture stops working.** If a helper drops their scrap of paper, those sales are lost from the book, though the money is in the tin. For counting clicks, losing a second's worth is fine. For money, it would never be; that's why payments went in the ledger, one line at a time.

## Terms used in this lesson
<!-- bite: 645eeffa-a600-43de-a2dc-2a27fc491fcd -->

1. **Local cache**: This is a cache inside one server's own memory. It's the fastest there is, but each server has its own, and they don't know about each other.
2. **Two-level cache**: This is a local cache in front of a shared one (Redis), in front of the database.
3. **LRU (least recently used)**: This is a rule for a full cache: throw out the entry nobody has asked for in the longest time.
4. **Negative caching**: This is caching the answer "not found", so repeated asks for something that doesn't exist don't reach the database.
5. **Write-behind**: This is writing changes to memory first and to the database later, in batches.

## Step 1: a cache in each server
<!-- bite: 8d940d01-eea8-46eb-b230-f03a493d2f94 -->

Caching with Redis 1's `get_or_load` puts the link in Redis. That takes the load off Postgres, but now Redis gets all 300 requests a second for one key. Redis can take that, but it's a network trip on every click, and with Redis split over several nodes, one key always lives on one node: a hot key is one busy node.

So each server keeps the hottest links in its own memory too. Python's `dict` remembers insertion order — delete a key and set it again and it moves to the end — which is everything an LRU needs. `app/shared/local_cache.py`:

```python
import time
from collections.abc import Callable


class LocalCache[V]:
    def __init__(self, size: int, ttl_seconds: float, now: Callable[[], float] = time.monotonic):
        self._size = size
        self._ttl = ttl_seconds
        self._now = now                       # injected, so tests move time without waiting
        self._map: dict[str, tuple[V, float]] = {}

    def get(self, key: str) -> V | None:
        hit = self._map.get(key)
        if hit is None:
            return None
        value, until = hit
        if until <= self._now():
            del self._map[key]
            return None
        del self._map[key]                    # reinsert: now the most recently used
        self._map[key] = hit
        return value

    def set(self, key: str, value: V) -> None:
        self._map.pop(key, None)
        self._map[key] = (value, self._now() + self._ttl)
        if len(self._map) > self._size:
            oldest = next(iter(self._map))    # first in: least recently used
            del self._map[oldest]

    def delete(self, key: str) -> None:
        self._map.pop(key, None)
```

Three ideas in a few lines:

1. **Insertion order is the LRU order.** Deleting a key and setting it again moves it to the end. So the first key is always the one used least recently, and that's the one thrown out when the cache is full: an LRU in 30 lines.
2. **A size limit.** 1,000 links at a few hundred bytes each is well under a megabyte. Without a limit, a local cache is a memory leak.
3. **A short TTL.** Each server's copy lives 30 seconds. That's the honest answer to "how stale can it be": when staff disable a link, a server may keep redirecting for up to 30 seconds. For a promo link, that's fine. (When [[backend/frameworks/fastapi/05-what-real-products-need/049-real-time-2|Real-time Updates 2]] brings Redis pub/sub, servers can be told at once; that's a practice task there.)

`now` is passed in (here it's `time.monotonic`, not wall-clock time, because TTLs care about elapsed seconds, not dates), so a test can move time forward without waiting.

## Step 2: two levels, and "not found"
<!-- bite: 888d58b3-9c2b-4120-97a5-a28d8984bac2 -->

The service now looks in three places, fastest first:

```python
local = LocalCache(size=1000, ttl_seconds=30)


async def find(code: str) -> dict:
    hit = local.get(code)
    if hit is not None:
        return hit
    value = await cache.get_or_load(
        f"link:{code}", 3600,
        lambda: load_link_or_missing(code),
        ttl_for=lambda v: 60 if v.get("missing") else 3600,
    )
    local.set(code, value)
    return value
```

where `load_link_or_missing` reads the row and returns either `{"url": ..., "expires_at": ..., "disabled": bool}` or `{"missing": True}`.

Two choices to notice:

1. **We cache the link, not the answer.** The cache holds the address and its end date; *whether it has ended* is checked on every click, against the clock. So a promo ending at 18:00 ends at 18:00, not up to an hour later when the cached copy expires.
2. **"Missing" is cached too.** Someone trying codes one after another (`4c93`, `4c94`, ...) would otherwise send every guess to Postgres. Now each code costs one database read, then comes from memory. Its TTL is only 60 seconds, so a brand-new link isn't hidden for an hour behind an old "not found" — that's what `ttl_for` in part 1's helper is for, used here for the first time.

When staff disable a link, the service writes Postgres first, then deletes `link:<code>` from Redis and from its own local cache. The other servers' local copies end within 30 seconds.

## Seeing the hot link
<!-- bite: 15de7442-8bbd-448c-ba0e-f8e7f1fa4c3f -->

One minute of the promo, and how many requests reach each level.

![Today's promo at 300 redirects a second for a minute: 18,000 redirects (300 × 60); each of 3 servers keeps the code in its own memory for 30 seconds, so Redis is asked 3 servers × 2 windows = 6 times; Redis keeps it for an hour, so Postgres is asked once; Redis alone would have had all 18,000 on one key](../../../images/fa-hot-link.svg)

## Step 3: counting clicks behind
<!-- bite: d8cbd040-2303-4266-90a5-5b68f9d9b9e7 -->

Now the counting. Instead of an `UPDATE` per click, each server adds clicks up in memory and a flush loop writes them all once a second, in one statement. `app/links/click_counter.py`:

```python
import asyncio


class ClickCounter:
    def __init__(self, pool):
        self._pool = pool
        self._pending: dict[str, int] = {}

    def count(self, code: str) -> None:
        self._pending[code] = self._pending.get(code, 0) + 1

    async def flush(self) -> None:
        if not self._pending:
            return
        batch = self._pending
        self._pending = {}                    # clicks during the write go in the new dict
        try:
            async with self._pool.acquire() as conn:
                await conn.execute(
                    """UPDATE links SET clicks = clicks + x.n
                         FROM unnest($1::text[], $2::int[]) AS x(code, n)
                        WHERE links.code = x.code""",
                    list(batch.keys()), list(batch.values()),
                )
        except Exception as err:
            for code, n in batch.items():     # put them back; try again next second
                self._pending[code] = self._pending.get(code, 0) + n
            print(f"click flush failed, counts kept: {err}")


async def run_flush_loop(counter: ClickCounter, stop: asyncio.Event) -> None:
    """The Background Jobs 1 worker-loop shape, for counting: tick, flush, repeat."""
    while not stop.is_set():
        await counter.flush()
        try:
            await asyncio.wait_for(stop.wait(), timeout=1)
        except TimeoutError:
            pass
```

The flush loop starts as a lifespan task beside the pool (counting must happen in each web process, because the pending dict lives there — `worker.py` can't flush counts it never sees; what Background Jobs 1's worker loop contributes is the *shape*: an interruptible tick loop owned by its process's lifecycle). At shutdown the stop event is set and one final `flush()` runs before the pool closes, so a polite stop loses nothing.

What the counter does:

1. **`unnest` turns two lists into rows.** `unnest(['4c92','4c93'], [287, 3])` is a little table of two rows, and the `UPDATE ... FROM` adds each count to its link. A thousand different links still make one statement.
2. **A fresh dict before writing.** Clicks that arrive while the write is happening go into the new dict, so none are counted twice or dropped.
3. **A failed write puts its counts back.** Postgres down for a moment means the counts wait in memory and go next second.
4. **Shutdown flushes.** The lifespan sets the stop event, awaits the flush task, runs one last `flush()`, and only then closes the pool. Until then, a hard kill loses up to a second of clicks — which is the exact trade next.

Be exact about the trade, because write-behind always loses something. If a server crashes, it loses the clicks it counted since its last flush: at most one second's worth, on that one server. At 300 clicks a second over 3 servers, that's 300 ÷ 3 = about 100 clicks per server. The redirects all happened; only the count is a little low.

That's a fine trade for a click count. It would be a terrible one for money, which is why `settle` never batches and the ledger is written in the same transaction as the payment.

## Seeing the clicks written behind
<!-- bite: fad8e9d8-f87c-49d1-966e-f5b73aab4faf -->

300 clicks a second, and what reaches Postgres.

![300 clicks a second over 3 servers: each server adds clicks in memory and its flush loop writes them once a second in one UPDATE, so Postgres gets 3 × 1 = 3 statements a second instead of 300; a server that crashes loses at most its last second, about 100 clicks (300 ÷ 3); one stopped politely flushes first and loses none](../../../images/fa-click-flush.svg)

## Step 4: the redirect now
<!-- bite: 72fff1f7-3db4-44d7-8013-db131a920056 -->

With both changes, the route from part 1 becomes:

```python
@app.get("/l/{code}", include_in_schema=False)
async def follow_link(code: str):
    if not CODE_RE.match(code):
        return HTMLResponse(NOT_FOUND_PAGE, status_code=404)

    found = await links_service.follow(code)     # find() + the ended check, every click
    if found.kind == "missing":
        return HTMLResponse(NOT_FOUND_PAGE, status_code=404)
    clicks.count(code)                            # in memory; never waits on Postgres
    if found.kind == "ended":
        return HTMLResponse(ENDED_PAGE, status_code=410)
    return RedirectResponse(found.url, status_code=302, headers={"Cache-Control": "no-store"})
```

Made-up codes aren't counted (there's no row to add them to). Clicks on an ended link are: someone did open it, and Mama may want to know the flyers are still being read.

`GET /links/{code}/stats` (the management router, ×3 mounts — one more operation per mount, contract pin 95 → **98**) reads `clicks` from Postgres and says the number may be up to a second behind. If Mama ever wants clicks per hour or per area, that's not a counter's job; each click would become an event, as in [[backend/frameworks/fastapi/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], and a separate store would add them up.

## Step 5: testing
<!-- bite: 70a09e66-5dab-474b-8165-ffc2ba3284c0 -->

Three tests, none of them slow:

1. **`LocalCache`**, with a fake clock: an entry is there at 29 seconds and gone at 31; with a size of 2, using `a` then adding `c` throws out `b`, not `a`.
2. **The click counter**, with a fake pool that records queries and can be told to fail: 5 clicks on one code and 2 on another make one statement with `[5, 2]`; after a failed flush, the next flush carries the same counts.
3. **The route**, through Testing 1's `ASGITransport` with part 1's memory cache: 10 redirects of one code read the repository once; a disabled link answers `410` after its local entry is deleted; an unknown code read twice reaches the repository once.

## The Python in this lesson
<!-- bite: d8c0d11e-2b47-47a7-900e-0be87973e9d4 -->

1. **`class LocalCache[V]`**: A generic class (Python 3.12's syntax): one cache implementation, typed by what it holds. `LocalCache[dict]` is the link cache; the same class could hold anything.
2. **`next(iter(self._map))`**: The first key in insertion order — with the delete-and-reinsert dance in `get`, that's always the least recently used entry.
3. **`time.monotonic` as the default clock**: Elapsed-time clock, immune to wall-clock jumps. TTLs want durations, not dates.
4. **`self._pending = {}` before the `await`**: Swapping the dict *before* the write is what makes clicks-during-write land in the next batch instead of vanishing or doubling.
5. **`asyncio.wait_for(stop.wait(), timeout=1)`**: The interruptible sleep from Background Jobs 1 — shutdown wakes the flush loop at once instead of waiting out the second.

## Your project so far
<!-- bite: 0961a68e-d5ff-498d-99c2-f9a97d5d3600 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 98 operations (stats route x3)
└── app/
    ├── factory.py                ← lifespan starts the flush task; stop event + final flush at shutdown
    ├── shared/
    │   └── local_cache.py        ← NEW: LocalCache (size limit, TTL, dict-order LRU)
    └── links/
        ├── service.py            ← find(): local, then Redis, then Postgres; "missing" cached for 60 s
        ├── click_counter.py      ← NEW: count() in memory, flush loop, counts kept on failure
        └── routes.py             ← GET /links/{code}/stats
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: fc3ee6ff-68be-4252-9a71-faa24ef80bb0 -->

1. **A local cache with no size limit.** It grows until the server runs out of memory. Always cap it.
2. **Caching the decision instead of the facts.** Cache "ok, go to X" and an expired promo keeps working until the cache expires. Cache the link and decide on each click.
3. **Not caching "not found".** Anyone guessing codes then reaches the database on every guess.
4. **An `UPDATE` per click on a hot row.** Every click waits for the one before. Count in memory, write in batches.
5. **Write-behind for things that must not be lost.** Counts can lose a second. Money, orders and anything a customer was promised can't.

## Check your understanding
<!-- bite: a8186581-051c-426b-bd02-f78b4f5e74a7 -->

Try each one before you open the answer.

1. <!-- q: open id="dcf3e216" -->
   A promo gets 300 redirects a second for 60 seconds, spread over 3 servers. Each server's local cache keeps the link for 30 seconds, and Redis keeps it for an hour. How many redirects are there, how many reach Redis, and how many reach Postgres?

   <details><summary>Answer</summary>

   300 × 60 = 18,000 redirects. Each server asks Redis once per 30-second window, and 60 seconds is 2 windows, so 3 × 2 = 6 reach Redis. Redis keeps it for an hour, so Postgres is asked once.

   </details>

2. <!-- q: mcq id="01e59d28" -->
   Staff disable the promo link. Server A handled the request and deleted its own copy. How long can servers B and C keep redirecting it?

   - [x] Up to 30 seconds, until their local copies expire
   - [ ] Up to an hour, until Redis's copy expires
   - [ ] Not at all; every server stops at once
   - [ ] Until they are restarted

   <details><summary>Answer</summary>

   Up to 30 seconds. The service deleted the Redis copy, so B and C will load the disabled link the next time they go to Redis, which is when their 30-second local copies expire.

   </details>

3. <!-- q: open id="18592ee6" -->
   300 clicks a second are spread evenly over 3 servers, and each flushes once a second. How many `UPDATE` statements a second reach Postgres, and how many clicks can one server's crash lose at most?

   <details><summary>Answer</summary>

   3 statements a second (3 servers × 1), one per server flush, instead of 300. Each server handles 300 ÷ 3 = 100 clicks a second, so a crash loses at most about 100: the clicks since its last flush.

   </details>

4. <!-- q: mcq id="aea4e351" -->
   Why does `find` cache `{"missing": True}` for codes that don't exist?

   - [x] So someone trying made-up codes reaches the database once per code, not once per try
   - [ ] So the 404 page loads faster for real customers
   - [ ] Because Redis can't store null
   - [ ] So deleted links come back automatically

   <details><summary>Answer</summary>

   A scanner trying codes, or a bot retrying a typo, would otherwise send every request to Postgres. Caching "not found" stops that. Its TTL is kept short so a new link isn't hidden for long.

   </details>

5. <!-- q: mcq id="863fc45d" -->
   The promo ends at 18:00, and its link was cached at 17:55 for an hour. What happens at 18:01?

   - [x] 410, because the end date is checked on every click
   - [ ] 302 until 18:55, when the cache expires
   - [ ] 404, because the cache is deleted at 18:00
   - [ ] 302, because cached links never end

   <details><summary>Answer</summary>

   410. The cache holds the link's facts, including `expires_at`, not the decision. Every click compares `expires_at` with the clock, so the promo ends on time.

   </details>

## Practice
<!-- bite: 6c7d1228-2895-4269-8f2d-5be2769ca69d -->

1. Add `LocalCache` with its tests, the two-level `find`, and the click counter with its flush loop.
2. Change the redirect route, and make the lifespan flush on shutdown.
3. Load-test one code (`hey` or `wrk` against `http://localhost:8000/l/<code>` from a spare terminal; redirect responses are cheap to generate, which is the point).

**Done when** the tests pass; during the load test, Postgres's `pg_stat_statements` (or a log of queries) shows about one `UPDATE ... unnest` a second per server instead of one per click; the click count after the test is within a second's worth of the load tool's total; and a disabled link answers `410` from every server within 30 seconds.

## Before moving on
<!-- bite: f0253507-19d2-47e9-8101-c2119b0f579d -->

The busiest link is now the cheapest: answered from each server's own memory, with Postgres asked about once an hour, and its clicks counted with one write a second.

Look at what's still slow, though. The kitchen screen. The cooks still have to *refresh* to see new orders, and in a lunch rush a paid order can sit unseen for a minute. Caching made reads faster. The kitchen doesn't want faster reads; it wants to be **told** the moment something changes.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/048-real-time-1|Real-time Updates 1: A Stream for the Kitchen]]. Polling, SSE and WebSockets compared, and a stream that tells the kitchen the moment an order is paid.

## Related
<!-- bite: 2e6a6461-94a1-4234-88f4-d5459f5ee7f9 -->

- [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]] — local caches and a shared cache across three servers
- [[backend/09-caching/08-distributed-caching-2/index|Distributed Caching 2]] — keys spread over cache nodes, and the hot key
- [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]] — what write-behind loses, measured
- [[backend/frameworks/fastapi/05-what-real-products-need/046-short-links-1|Previous: Short Links 1]]

## About this lesson
<!-- bite: 4e86c279-7e40-4b6f-a873-063678acf150 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|Short Links 2]] in FastAPI/asyncpg idiom, and not run. Adaptations pinned: the local cache is a `dict`-order LRU (`class LocalCache[V]`, injected `time.monotonic` clock) in front of part 1's Redis cache, with `ttl_for` (60 s for `{"missing": True}`, 3600 s otherwise) used for negative caching; the click flush is Background Jobs 1's worker-loop shape run as a lifespan-owned asyncio task in each web process — the pending dict is per-process state, so `worker.py` cannot flush another process's counts, and the lesson says so. The stats route (×3 mounts) takes the contract pin 95 → 98. Live-check risks: `unnest($1::text[], $2::int[])` list binding through asyncpg, generic-class syntax in the installed Python, flush-task shutdown ordering against pool close, and `pg_stat_statements` availability for the practice walk.
- **Level:** Intermediate → Advanced. Lesson 47, part 2 of 2 on short links, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers hot keys, a local LRU cache with a TTL in front of Redis, negative caching, caching facts rather than decisions, click counts written behind by a flush loop with `UPDATE ... FROM unnest`, and exactly what a crash loses.
