---
id: d7934d8f-409d-4470-b4e4-c43e20927219
---

# Short Links 2: Hot Links, Click Counts and Many Servers

**A hot key is one cache key that gets almost all the traffic, so the cache level in front of the database becomes the bottleneck itself.**

## Before you start
<!-- bite: 917ea520-08c5-4014-aa29-5dee09e7e7f4 -->

You should have codes, destinations and redirects from [[backend/frameworks/flask/05-what-real-products-need/046-short-links-1|Short Links 1: Codes, Redirects and Safe Destinations]], and Redis cache-aside from Caching 1.

After this lesson you will be able to:

1. Keep hot links in a thread-safe local LRU in each web process, in front of Redis — with the counts to prove what each level saves.
2. Cache "not found" too, at 60 seconds against an hour for real links.
3. Count clicks in memory and flush once a second from a composition-root thread — and state exactly what a crash loses.

## What a hot key is
<!-- bite: f6e47579-f06a-4b1d-a7cc-e53047bfa597 -->

Part 1 made every click read the link — and count it with a database write. A lunchtime promo is 300 clicks a second on one code. So how do redirects stop touching Postgres, and how do clicks get counted without a write apiece? Caching fixes the average case; the hot key is the one case averages hide. The fix is another level *closer* — in each process's own memory — accepting a few seconds of divergence between processes.

This is part 2 of 2. Local LRU, negative caching, write-behind clicks, and the flush loop's placement argued in Flask's own precedents.

## Where we stopped
<!-- bite: 9be3db46-7b2c-4d77-8a9c-15f6d68decfd -->

Part 1 left `follow` reading Postgres (and, in its first form, updating clicks) on every redirect. For three ordinary links that's nothing. For one promo code at 300 clicks a second, it's 300 reads and 300 writes a second on one row — the exact shape part 1's numbers warned about.

## Think of it like this
<!-- bite: 4f246f8d-3510-4a11-9561-35868bd77b3d -->

The promo code is the jollof pot at lunch: everyone wants the same one thing. Mama doesn't queue at the big store room for every plate; the cook keeps the pot by the stove (local cache), restocks from the store room (Redis) when it empties, and the store room restocks from the market (Postgres) rarely. Cooks counting plates taken — tally marks on a slate, totalled into the book once a minute, not after every plate.

**Where the picture stops working.** A slate tally can be lost if the slate is wiped — which is exactly the crash trade below, sized honestly. And in Flask the "cooks" are threads sharing one slate: two threads tallying at once must not lose or double a mark, which is why the local structures below carry locks the single-threaded picture doesn't need.

## Terms used in this lesson
<!-- bite: ecd95f74-4785-4ab0-8ef6-5a012d2a1ab0 -->

1. **Local (in-process) cache**: This is a small dict in each server's own memory, ahead of Redis. Fastest possible, but every server has its own copy, so copies diverge for their TTL.
2. **Negative caching**: This is caching "not found" as an answer, briefly, so guessing engines can't make every probe a database query.
3. **Write-behind**: This is accumulating changes in memory and writing them in batches. The trade is precise: a crash loses whatever hasn't been flushed yet, and nothing already answered is affected.

## Step 1: a cache in each server
<!-- bite: d7537cd9-7383-4566-bb13-81a0b86fefce -->

Caching with Redis 1's `get_or_load` puts the link in Redis. That takes the load off Postgres, but now Redis gets all 300 requests a second for one key. Redis can take that, but it's a network trip on every click, and with Redis split over several nodes, one key always lives on one node: a hot key is one busy node.

So each server keeps the hottest links in its own memory too. Python's `dict` remembers insertion order — delete a key and set it again and it moves to the end — which is everything an LRU needs. `app/shared/local_cache.py`:

```python
import threading
import time
from collections.abc import Callable


class LocalCache:
    """Per-process LRU over a dict's insertion order. Thread-safe: Flask is threaded."""

    def __init__(self, size: int, ttl_seconds: float, now: Callable[[], float] = time.monotonic):
        self._size = size
        self._ttl = ttl_seconds
        self._now = now                       # injected, so tests move time without waiting
        self._map: dict[str, tuple] = {}
        self._lock = threading.Lock()

    def get(self, key: str):
        with self._lock:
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

    def set(self, key: str, value) -> None:
        with self._lock:
            self._map.pop(key, None)
            self._map[key] = (value, self._now() + self._ttl)
            if len(self._map) > self._size:
                oldest = next(iter(self._map))    # first in: least recently used
                del self._map[oldest]

    def delete(self, key: str) -> None:
        with self._lock:
            self._map.pop(key, None)
```

Three ideas in a few lines:

1. **Insertion order is the LRU order.** Deleting a key and setting it again moves it to the end. So the first key is always the one used least recently, and that's the one thrown out when the cache is full: an LRU in 30 lines.
2. **A size limit.** 1,000 links at a few hundred bytes each is well under a megabyte. Without a limit, a local cache is a memory leak.
3. **A short TTL.** Each server's copy lives 30 seconds. That's the honest answer to "how stale can it be": when staff disable a link, a server may keep redirecting for up to 30 seconds. For a promo link, that's fine. (When [[backend/frameworks/flask/05-what-real-products-need/049-real-time-2|Real-time Updates 2]] brings Redis pub/sub, servers *could* be told at once; that's a practice task there, not a correctness need here.)

And the Flask-specific fourth idea, the one an async subject never pays for: **the lock**. `flask run` threaded, gunicorn threads, every button-mashing request thread shares this one dict. `get` mutating order (delete + reinsert) and `set` evicting are read-modify-write sequences; without the lock, two threads interleave them and lose entries or throw `RuntimeError: dictionary changed size during iteration`-class surprises. One `threading.Lock` around every operation is the whole fix — contention is trivial at dict-operation speeds. `now` is passed in (`time.monotonic`, because TTLs care about elapsed seconds, not dates), so a test can move time forward without waiting.

## Step 2: two levels, and "not found"
<!-- bite: a14fc17c-0070-4b30-84e8-8c336671cacc -->

The service now looks in three places, fastest first:

```python
def find(self, code: str) -> dict:
    hit = self._local.get(code)
    if hit is not None:
        return hit
    if self._cache is None:
        value = self._load_link_or_missing(code)
    else:
        value = self._cache.get_or_load(
            f"link:{code}", 3600,
            lambda: self._load_link_or_missing(code),
            ttl_for=lambda v: 60 if v.get("missing") else 3600,
        )
    self._local.set(code, value)
    return value
```

where `_load_link_or_missing` reads the row and returns either `{"url": ..., "expires_at": ..., "disabled": bool}` or `{"missing": True}`.

Two choices to notice:

1. **We cache the link, not the answer.** The cache holds the address and its end date; *whether it has ended* is checked on every click, against the clock. So a promo ending at 18:00 ends at 18:00, not up to an hour later when the cached copy expires.
2. **"Missing" is cached too.** Someone trying codes one after another (`4c93`, `4c94`, ...) would otherwise send every guess to Postgres. Now each code costs one database read, then comes from memory. Its TTL is only 60 seconds, so a brand-new link isn't hidden for an hour behind an old "not found" — that's what `ttl_for` in Caching 1's helper is for, used here for the first time.

When staff disable a link, the service writes Postgres first, then deletes `link:<code>` from Redis and from its own local cache. The other servers' local copies end within 30 seconds.

## Seeing the hot link
<!-- bite: 3ac2f9ae-ddc3-44d8-ac58-ad57ed03db56 -->

One minute of the promo, and how many requests reach each level.

![Today's promo at 300 redirects a second for a minute: 18,000 redirects (300 x 60); each of 3 servers keeps the code in its own locked local cache for 30 seconds, so Redis is asked 3 servers x 2 windows = 6 times; Redis keeps it for an hour, so Postgres is asked once; Redis alone would have had all 18,000 on one key](../../../images/fl-hot-link.svg)

## Step 3: counting clicks behind
<!-- bite: 77b72afe-df73-4c46-90fe-939a1947fc8a -->

Now the counting. Instead of an `UPDATE` per click, each server adds clicks up in memory and a flush loop writes them all once a second, in one statement. `app/links/click_counter.py`:

```python
import threading


class ClickCounter:
    """Write-behind click counts: count() in memory, flush() once a second."""

    def __init__(self, links_repository):
        self._links = links_repository
        self._pending: dict[str, int] = {}
        self._lock = threading.Lock()

    def count(self, code: str) -> None:
        with self._lock:
            self._pending[code] = self._pending.get(code, 0) + 1

    def flush(self) -> None:
        with self._lock:
            if not self._pending:
                return
            batch = self._pending
            self._pending = {}                    # clicks during the write go in the new dict
        try:
            self._links.add_clicks(batch)
        except Exception as err:
            with self._lock:
                for code, n in batch.items():     # put them back; try again next second
                    self._pending[code] = self._pending.get(code, 0) + n
            print(f"click flush failed, counts kept: {err}")


def run_flush_loop(counter: ClickCounter, stop: threading.Event) -> None:
    """The Background Jobs 1 worker-loop shape, for counting: tick, flush, repeat."""
    while not stop.wait(1):
        counter.flush()
```

**Where does the flush loop live in this subject?** The FastAPI sibling runs it as a lifespan task in each web process, and argues `worker.py` can't flush counts it never sees — the pending dict is per-process state. That argument applies *doubly* here, with a Flask twist: under gunicorn's threaded workers, the pending dict is also shared across that process's request threads (hence the lock), and no other process can see it at all. So the loop follows this subject's own precedent from Payments and Webhooks 3's sender: a **daemon thread started by the composition root's real-services path** in `create_app`, never on import, never in tests (they inject the counter and call `flush()` directly):

```python
    if built:   # real-services path only
        stop_flush = threading.Event()
        threading.Thread(target=run_flush_loop, args=(click_counter, stop_flush),
                         daemon=True, name="click-flush").start()
        atexit.register(stop_flush.set)
        atexit.register(click_counter.flush)   # final flush at polite exit
```

The `worker.py`-thread alternative was considered and rejected for the reason above: `worker.py` is a different process with a different, empty dict. What Background Jobs 1 contributes is the *shape* — an interruptible tick loop owned by its process's lifecycle — not the location. At shutdown, `atexit` sets the stop and runs one last `flush()` before the pool closes, so a polite stop loses nothing. (Verified in scratch: three redirects landed in `links.clicks` within a second and a half of the flush thread ticking, with no per-click write.)

What the counter does:

1. **`unnest` turns two lists into rows.** `unnest(['4c92','4c93'], [287, 3])` is a little table of two rows, and the `UPDATE … FROM` adds each count to its link. A thousand different links still make one statement.
2. **A fresh dict before writing.** Clicks that arrive while the write is happening go into the new dict, so none are counted twice or dropped.
3. **A failed write puts its counts back.** Postgres down for a moment means the counts wait in memory and go next second.
4. **Shutdown flushes.** The `atexit` final flush runs before the pool closes (pool close is itself an `atexit` handler registered earlier, so order at exit runs flush first — registration order is LIFO at exit). Until then, a hard kill loses up to a second of clicks — which is the exact trade next.

Be exact about the trade, because write-behind always loses something. If a server crashes, it loses the clicks it counted since its last flush: at most one second's worth, on that one server. At 300 clicks a second over 3 servers, that's 300 ÷ 3 = about 100 clicks per server. The redirects all happened; only the count is a little low.

That's a fine trade for a click count. It would be a terrible one for money, which is why `settle` never batches and the ledger is written in the same transaction as the payment.

## Seeing the clicks written behind
<!-- bite: b7c9b917-3377-4b59-909c-3b13108f6448 -->

300 clicks a second, and what reaches Postgres.

![300 clicks a second over 3 servers: each web process adds clicks in a locked dict and its composition-root flush thread writes them once a second in one UPDATE FROM unnest statement, so Postgres gets 3 statements a second instead of 300; a crash loses at most one server-second, about 100 clicks (300/3); a polite stop flushes via atexit first and loses none](../../../images/fl-click-flush.svg)

## Step 4: the redirect now
<!-- bite: fb491548-616c-4678-8821-cf3b7528333e -->

With both changes, the route from part 1 becomes:

```python
@redirect_bp.get("/<code>")
def follow_link(code):
    if not CODE_RE.match(code):
        return _html(NOT_FOUND_PAGE, 404)

    found = links_service.follow(code)     # local cache -> Redis -> Postgres, ended judged fresh
    if found["kind"] == "missing":
        return _html(NOT_FOUND_PAGE, 404)
    if click_counter is not None:
        click_counter.count(code)          # in memory; never waits on Postgres
    if found["kind"] == "ended":
        return _html(ENDED_PAGE, 410)
    response = redirect(found["url"], code=302)
    response.headers["Cache-Control"] = "no-store"
    return response
```

Made-up codes aren't counted (there's no row to add them to). Clicks on an ended link are: someone did open it, and Mama may want to know the flyers are still being read.

`GET /links/<code>/stats` (the management blueprint — one more operation, contract pin 49 → **50**) reads `clicks` from Postgres and says the number may be up to a second behind in its `note`. If Mama ever wants clicks per hour or per area, that's not a counter's job; each click would become an event, as in [[backend/frameworks/flask/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], and a separate store would add them up.

## Step 5: testing
<!-- bite: 4dcb6b94-1d60-43c0-b17c-6b9f06230ebd -->

Three tests, none of them slow:

1. **`LocalCache`**, with a fake clock: an entry is there at 29 seconds and gone at 31; with a size of 2, using `a` then adding `c` throws out `b`, not `a`. Add a threaded smoke test: 8 threads hammering `get`/`set` on one cache never raise and never exceed the size.
2. **The click counter**, with a fake repository that records batches and can be told to fail: 5 clicks on one code and 2 on another make one `add_clicks` call with `[5, 2]`; after a failed flush, the next flush carries the same counts.
3. **The route**, through the test client with the in-memory cache and repository: 10 redirects of one code read the repository once; a disabled link answers `410` after its local entry is deleted; an unknown code read twice reaches the repository once (the 60-second negative entry).

## The Python in this lesson
<!-- bite: 82566a45-fb60-4571-8f97-9138f33ffea8 -->

1. **`threading.Lock` around every `LocalCache` operation**: The async sibling needed no lock (one event loop, no awaits mid-operation). Threaded Flask interleaves at any bytecode boundary, so the dict's LRU dance — delete, reinsert, evict-first — is one locked critical section. Dict operations are nanoseconds; the lock is never the bottleneck.
2. **`OrderDict`-free LRU from dict order**: Deleting and re-setting a key moves it to the end, so `next(iter(map))` is the least-recently-used key by construction. No extra index to keep in sync — and under the lock, no race on it either.
3. **`stop.wait(1)` as the flush tick**: The interruptible sleep from Payments and Webhooks 3, reused: shutdown wakes the flush thread instantly instead of letting it sleep through its second.
4. **Daemon flush thread + `atexit` final flush**: The composition-root thread pattern (038's sender) applied to per-process state. Daemon means a hard kill loses at most the unflushed second — stated, sized, accepted; polite exit flushes first.
5. **`unnest(codes::text[], counts::bigint[])`**: Two Python lists become a two-column rowset Postgres can `UPDATE … FROM` in one statement, whatever the number of hot codes.

## Your project so far
<!-- bite: 0aa55037-6ca9-4b1c-99b2-5e5ad809c106 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 50 operations (links stats route)
└── app/
    ├── main.py                   ← click-flush daemon thread in the real-services path; atexit final flush
    ├── links/
    │   ├── service.py            ← find(): local LRU -> Redis (ttl_for 60/3600) -> repository
    │   ├── click_counter.py      ← NEW: locked pending dict, swap-and-flush, run_flush_loop
    │   └── routes.py             ← redirect counts in memory; stats route gains the lag note
    └── shared/
        └── local_cache.py        ← NEW: thread-safe LocalCache (locked dict-order LRU)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 3c369b20-174c-48bd-8559-0080d41c48eb -->

1. **An unlocked cache in a threaded server.** Flask's dev server and gunicorn threads share the dict; unsynchronised delete-reinsert-evict races lose entries and can corrupt iteration. One lock per cache, always.
2. **Caching the *answer* instead of the link.** Cache the URL and its end date; judge "ended" fresh on every click, or a promo outlives its end by a TTL.
3. **Not caching "missing".** Probe traffic (`4c93`, `4c94`, …) becomes a Postgres query per guess. Negative-cache at 60s against an hour for real links.
4. **Putting the flush loop in `worker.py`.** The pending counts live in the web process that took the clicks; a worker process's dict is empty forever. Per-process state flushes from the process that owns it — composition-root thread, 038 precedent.
5. **Forgetting the polite-exit flush.** Without the `atexit` final flush, every deploy drops up to a second of clicks per server for no reason.
6. **Write-behind for money.** The 100-click crash loss is fine for clicks and catastrophic for payments. `settle` and the ledger never batch; that contrast is the lesson.

## Check your understanding
<!-- bite: 2abae4b5-a4c8-44a0-971b-00e79c301ad2 -->

Try each one before you open the answer.

1. <!-- q: exact id="ac536eff" answer="6" -->
   A promo runs at 300 redirects a second for 60 seconds across 3 servers, each with a 30-second local cache in front of a 1-hour Redis cache. How many times is Redis asked for the hot code?

   <details><summary>Answer</summary>

   6: each server misses its local cache twice in the minute (two 30-second windows), so Redis is asked 3 × 2 = 6 times — and Postgres once, on the first of those.

   </details>

2. <!-- q: mcq id="643dd2a5" -->
   Why does `LocalCache` need a `threading.Lock` in this subject when the async sibling's didn't?

   - [x] Flask request threads share the one dict and interleave at any bytecode boundary: the delete-reinsert-evict sequence is read-modify-write and races without the lock
   - [ ] Python dicts are not thread-safe for any operation, including reads
   - [ ] The lock is needed for the TTL arithmetic specifically
   - [ ] `time.monotonic` requires synchronisation

   <details><summary>Answer</summary>

   Single dict operations are atomic enough under the GIL; the *sequence* (check expiry, delete, reinsert to refresh LRU order, evict first) is not. The lock makes the sequence one critical section — the threaded spelling of the async version's "no await in between".

   </details>

3. <!-- q: open id="17be59e7" -->
   A server crashes hard with 300 clicks/second across 3 servers. How many clicks are lost, at most, and what is *not* lost?

   <details><summary>Answer</summary>

   At most about 100: one server's unflushed second (300 ÷ 3 per server, flushed every second). Not lost: any redirect — every click already answered 302 from cache; only the count is short, by at most that second, on that one server.

   </details>

4. <!-- q: mcq id="365c4044" -->
   Why does the flush loop run as a composition-root daemon thread in the web process, not in `worker.py`?

   - [x] The pending counts live in the web process that took the clicks (per-process state, shared across its threads); `worker.py` is a different process whose dict would stay empty forever
   - [ ] `worker.py` cannot connect to Postgres
   - [ ] Threads are forbidden in the worker
   - [ ] The flush must run in the request thread

   <details><summary>Answer</summary>

   Placement follows state: whoever holds the pending dict flushes it. The composition-root daemon thread is this subject's Payments-and-Webhooks-3 precedent for exactly such per-process loops, with the `atexit` final flush for polite stops.

   </details>

5. <!-- q: open id="651e0199" -->
   A code is probed (`/l/zzzz`) and answered "missing", cached negatively for 60 seconds. A minute later staff create that exact code. What happens on the next redirect, and why is the answer acceptable?

   <details><summary>Answer</summary>

   It can still answer 404 for up to the remaining seconds of the 60-second negative TTL (per server: local 30s and Redis 60s bounds). Acceptable because codes are minted in order and a staff-created code being guessed *before* creation, then clicked within the minute, is a vanishing corner — and the alternative (no negative caching) lets probe traffic hammer Postgres indefinitely.

   </details>

6. <!-- q: mcq id="5d9e96d0" -->
   The promo ends at 18:00 (`expires_at`). The link is cached in Redis for an hour and locally for 30 seconds. When does it actually start answering 410?

   - [x] At 18:00 sharp, on every server: the caches hold the URL and its end date, and "ended" is judged fresh against the clock on every click
   - [ ] When the Redis copy expires, up to an hour late
   - [ ] When each server's local copy expires, up to 30 seconds late
   - [ ] At the next `link:<code>` invalidation

   <details><summary>Answer</summary>

   Cache the link, not the answer: `expires_at` travels in the cached value, and the ended check runs per click. Expiry is a fact evaluated now, never a cached verdict.

   </details>

## Practice
<!-- bite: ba470ca6-ce2d-4ba7-8ea1-99739fcf4f43 -->

1. With the test client and counting repository (Step 5's tests, written as a script): 10 redirects of one code reach the repository once; 10 probes of one missing code reach it once; a disabled link 410s immediately after its local entry is deleted.
2. Thread-smoke the `LocalCache`: 8 threads × 1,000 mixed get/set on one size-100 cache, asserting size never exceeds 100 and nothing raises.

**Done when** one hot code costs Redis 6 reads and Postgres 1 read in the minute scenario, clicks land in Postgres within a second via one statement per flush, a hard kill loses at most ~100 clicks at promo scale (and the stats note says the count may lag), and the threaded smoke test is clean.

## Before moving on
<!-- bite: 41a5d75a-31cf-4cbe-b5a0-d66998e1436f -->

Short links survive lunch: local caches absorb the hot code, probes cost one read each, and clicks batch into one statement a second per server — with the crash loss named and sized.

Next, updates the other way: instead of the client asking, the server *tells* — a stream for Mama's kitchen screen.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/048-real-time-1|Real-time Updates 1: A Stream for the Kitchen]]. Polling vs SSE vs WebSockets, a `Response` streaming generator over Postgres LISTEN/NOTIFY on a dedicated connection, heartbeats, and snapshot-then-changes.

## Related
<!-- bite: 44c3b517-f45c-4d8d-8732-71abcc246678 -->

- [[backend/frameworks/flask/05-what-real-products-need/046-short-links-1|Previous: Short Links 1]]
- [[backend/frameworks/flask/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] — the composition-root daemon thread this lesson's flush loop follows

## About this lesson
<!-- bite: 35d1c367-7ab8-4785-b877-3b2db58b5f36 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|Short Links 2]] in Flask idiom (thread-safe `LocalCache` — the lock the async sibling doesn't need, threaded Flask does; click flush loop placed as a composition-root daemon thread per the Payments-and-Webhooks-3 sender precedent, with the `worker.py` alternative rejected aloud because pending counts are per-web-process state), and not run as a whole. Verified in scratch while writing: `LocalCache` LRU/TTL behaviour, click counts landing via one flush with the flush thread ticking against real Postgres (`clicks == 3` within a second), negative-cache shapes at 60/3600, and the redirect answers unchanged through both cache levels. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). Contract pin 49 → 50 (stats route, one mount in this subject).
- **Level:** Intermediate → Advanced. Lesson 47, part 2 of 2 on short links, in [[backend/frameworks/flask/index|Flask]]. Covers the hot-key problem with its arithmetic (18,000 → 6 → 1), a locked dict-order LRU local cache, two-level lookup with negative caching, judging "ended" fresh per click, write-behind click counting with swap-and-flush semantics, and the flush loop's placement as per-process state in a threaded server.
