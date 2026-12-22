---
id: 86a9c5ac-2d9f-44f1-bcce-d1b8e91a66bf
---

# Short Links 2: Hot Links, Click Counts and Many Servers

**A hot key is one cache key that gets a large share of all the traffic at once.**

## Before you start
<!-- bite: c038b310-004f-4a8b-9255-2e9fe68408fb -->

You should have:

1. Short links from [[backend/frameworks/net-http/05-what-real-products-need/047-short-links-1|Short Links 1]]: codes, `Follow`, and `clicks` counted by one `UPDATE` per click.
2. `GetOrLoad` from [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]] — the helper this lesson extends, twice.

After this lesson you will be able to:

1. Put a small cache inside each server in front of Redis, and say how stale it can be.
2. Cache "there's no such code" too, so made-up codes don't reach the database.
3. Count clicks in memory and write them once a second, knowing exactly what a crash can lose.

## What a hot key is
<!-- bite: e94fcc82-eb6f-45c4-8ac3-c921b9ab6623 -->

At 12:00 Mama's promo SMS reaches 20,000 phones. For the next few minutes, one short link gets 300 clicks a second, and every one of them waits for the same row in Postgres. How do we make the most popular link the cheapest one to serve? **A cache spreads load across many keys, but one key lives in one place, so a hot key makes one Redis (or one Postgres row) do all the work.** Today's promo link is Mama Put's hot key: most clicks at noon are for one code.

This is part 2 of 2. Part 1 made codes and redirects. Here we make the hot link cheap, from three servers, and count its clicks without a queue at one row.

## Where we stopped
<!-- bite: 51addd19-2e7a-4176-a394-0c90b645cd4d -->

Each redirect in Short Links 1 ran one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1 RETURNING url, expires_at, disabled_at
```

It's correct, and for a quiet link it's fine. At 300 a second on one link, two things go wrong:

1. **They queue.** An `UPDATE` locks its row until it commits. Three hundred updates of one row a second take turns, one at a time, and every redirect waits for the ones before it.
2. **They pile up.** Postgres never changes a row in place; each `UPDATE` writes a new copy and leaves the old one for the cleaner (`VACUUM`). 300 copies a second of one row is a lot of rubbish for one number.

The two jobs, finding the address and counting the click, need different fixes. Finding gets a cache. Counting gets written behind.

## Think of it like this
<!-- bite: 406e4179-bd8c-4ae6-b819-a0c358d6e42c -->

When the December promo starts, Mama doesn't walk to her book for every customer asking "where's the promo?". She writes it on a card and gives one card to each of her three helpers at the counter. They answer from the card. Every half hour, each helper checks the card against the book.

And she doesn't write each sale in the book as it happens. Each helper keeps a tally on a scrap of paper, and every few minutes adds the tally to the book in one line.

**Where the picture stops working.** If a helper drops their scrap of paper, those sales are lost from the book, though the money is in the tin. For counting clicks, losing a second's worth is fine. For money, it would never be; that's why payments went in the ledger, one line at a time ([[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-4|Payments and Webhooks 4]]).

## Terms used in this lesson
<!-- bite: da85a9f7-40a2-4cb9-8329-285ebf6a74b4 -->

1. **Local cache**: This is a cache inside one server's own memory. It's the fastest there is, but each server has its own, and they don't know about each other.
2. **Two-level cache**: This is a local cache in front of a shared one (Redis), in front of the database.
3. **LRU (least recently used)**: This is a rule for a full cache: throw out the entry nobody has asked for in the longest time.
4. **Negative caching**: This is caching the answer "not found", so repeated asks for something that doesn't exist don't reach the database.
5. **Write-behind**: This is writing changes to memory first and to the database later, in batches.

## Step 1: a cache in each server
<!-- bite: 53328496-f58b-468a-90ea-7516c63b29ae -->

Caching with Redis 1's `GetOrLoad` puts the link in Redis. That takes the load off Postgres, but now Redis gets all 300 requests a second for one key. Redis can take that, but it's a network trip on every click, and with Redis split over several nodes, one key always lives on one node: a hot key is one busy node.

So each server keeps the hottest links in its own memory too. `internal/links/localcache.go` — a generic LRU on `container/list`, the standard library's list:

```go
package links

import (
	"container/list"
	"sync"
	"time"
)

// LocalCache is a small in-process LRU cache: at most max entries, each
// living at most ttl. Safe for concurrent use.
type LocalCache[V any] struct {
	mu      sync.Mutex
	max     int
	ttl     time.Duration
	now     func() time.Time
	order   *list.List // front = least recently used
	entries map[string]*list.Element
}

type localEntry[V any] struct {
	key    string
	value  V
	expiry time.Time
}

func NewLocalCache[V any](max int, ttl time.Duration, now func() time.Time) *LocalCache[V] {
	return &LocalCache[V]{max: max, ttl: ttl, now: now,
		order: list.New(), entries: make(map[string]*list.Element)}
}

func (c *LocalCache[V]) Get(key string) (V, bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	el, ok := c.entries[key]
	if !ok {
		var zero V
		return zero, false
	}
	e := el.Value.(*localEntry[V])
	if !c.now().Before(e.expiry) {
		c.remove(el)
		var zero V
		return zero, false
	}
	c.order.MoveToBack(el) // most recently used now
	return e.value, true
}

func (c *LocalCache[V]) Set(key string, value V) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if el, ok := c.entries[key]; ok {
		e := el.Value.(*localEntry[V])
		e.value, e.expiry = value, c.now().Add(c.ttl)
		c.order.MoveToBack(el)
		return
	}
	el := c.order.PushBack(&localEntry[V]{key: key, value: value, expiry: c.now().Add(c.ttl)})
	c.entries[key] = el
	if c.order.Len() > c.max {
		c.remove(c.order.Front()) // the least recently used
	}
}

func (c *LocalCache[V]) Delete(key string) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if el, ok := c.entries[key]; ok {
		c.remove(el)
	}
}

func (c *LocalCache[V]) remove(el *list.Element) {
	c.order.Remove(el)
	delete(c.entries, el.Value.(*localEntry[V]).key)
}
```

## Step 1: how the local cache works
<!-- bite: 95a03a91-0b76-4825-a2f3-1aff843f32e2 -->

Three ideas in a few lines.

1. **A list remembers the order keys were used.** `Get` moves the entry to the back; the front is always the least recently used, and that's the one thrown out when the cache is full: an LRU in about fifty lines, no third-party code.
2. **A size limit.** 1,000 links at a few hundred bytes each is well under a megabyte. Without a limit, a local cache is a memory leak.
3. **A short TTL.** Each server's copy lives 30 seconds. That's the honest answer to "how stale can it be": when staff disable a link, a server may keep redirecting for up to 30 seconds. For a promo link, that's fine. (The Redis pub/sub from [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]] could tell every server at once; that's a practice task there.)

`now` is passed in, so a test can move time forward without waiting — the same injected-clock trick the whole app uses.

## Step 2: two levels, and "not found"
<!-- bite: 042d5320-5f2f-4dda-9be4-3e7aa02e6827 -->

The service now looks in three places, fastest first:

```go
// Cached is what the caches hold: the link's facts, or "not found".
// Whether it has ended is decided per click, against the clock.
type Cached struct {
	Missing   bool       `json:"missing,omitempty"`
	URL       string     `json:"url,omitempty"`
	ExpiresAt *time.Time `json:"expiresAt,omitempty"`
	Disabled  bool       `json:"disabled,omitempty"`
}

func (s *Service) find(ctx context.Context, code string) (Cached, error) {
	if hit, ok := s.local.Get(code); ok {
		return hit, nil
	}
	value, err := cache.GetOrLoadTTL(ctx, s.cache, "link:"+code,
		func(v Cached) time.Duration {
			if v.Missing {
				return time.Minute // a brand-new link shouldn't hide for an hour
			}
			return time.Hour
		}, func(ctx context.Context) (Cached, error) {
			link, err := s.store.FindByCode(ctx, code)
			if errors.Is(err, ErrLinkNotFound) {
				return Cached{Missing: true}, nil // a value, not an error: errors aren't cached
			}
			if err != nil {
				return Cached{}, err
			}
			return Cached{URL: link.URL, ExpiresAt: link.ExpiresAt, Disabled: link.DisabledAt != nil}, nil
		})
	if err != nil {
		return Cached{}, err
	}
	s.local.Set(code, value)
	return value, nil
}
```

`GetOrLoadTTL` is `GetOrLoad`'s sibling, added to the cache package: the same body, except the TTL is worked out from the loaded value — `ttlFor(v)` — instead of fixed. (In `GetOrLoad` as written in Caching with Redis 1, the jitter uses that per-value TTL, so missing stays short and found stays long.) Two choices to notice:

1. **We cache the link, not the answer.** The cache holds the address and its end date; *whether it has ended* is checked on every click, against the clock. So a promo ending at 18:00 ends at 18:00, not up to an hour later when the cached copy expires.
2. **"Missing" is cached too.** Someone trying codes one after another (`4c93`, `4c94`, ...) would otherwise send every guess to Postgres. Now each code costs one database read, then comes from each server's memory. And a *new* link isn't hidden long: its "missing" copy dies in Redis after a minute (and each server's local copy within 30 seconds).

When staff disable a link, the service writes Postgres first, then deletes the key: the cache package gains a `Delete(ctx, key)` (one `DEL` in the Redis store, a `delete` in the memory store), and this server's local entry goes too. The other servers' local copies end within 30 seconds.

## Seeing the hot link
<!-- bite: 0e25d47f-5598-4249-bf68-e4cc3e33be62 -->

One minute of the promo, and how many requests reach each level.

![Today's promo at 300 redirects a second for a minute: 18,000 redirects; each of 3 servers keeps the code in its own memory for 30 seconds, so Redis is asked 6 times (2 misses per server per minute); Redis keeps it for an hour, so Postgres is asked once. Redis alone would have had all 18,000 on one key](../../../images/nh-hot-link.svg)

## Step 3: counting clicks behind
<!-- bite: 226f1bc5-6f88-4306-b5e4-368c9065b606 -->

Now the counting. Instead of an `UPDATE` per click, each server adds clicks up in memory and writes them all once a second, in one statement. `internal/links/clicks.go`:

```go
package links

// ClickCounter adds clicks up in memory and writes them once a second.
// A crash loses at most the last second — counted below, on purpose.
type ClickCounter struct {
	pool    *pgxpool.Pool
	log     *slog.Logger
	mu      sync.Mutex
	pending map[string]int64
}

func NewClickCounter(pool *pgxpool.Pool, log *slog.Logger) *ClickCounter {
	return &ClickCounter{pool: pool, log: log, pending: map[string]int64{}}
}

// Count records one click. It never touches Postgres, so a redirect never waits for it.
func (c *ClickCounter) Count(code string) {
	c.mu.Lock()
	c.pending[code]++
	c.mu.Unlock()
}

func (c *ClickCounter) Flush(ctx context.Context) error {
	c.mu.Lock()
	batch := c.pending
	c.pending = map[string]int64{} // clicks during the write go in the new map
	c.mu.Unlock()
	if len(batch) == 0 {
		return nil
	}
	codes := make([]string, 0, len(batch))
	counts := make([]int64, 0, len(batch))
	for code, n := range batch {
		codes = append(codes, code)
		counts = append(counts, n)
	}
	_, err := c.pool.Exec(ctx, `
		UPDATE links SET clicks = clicks + x.n
		  FROM unnest($1::text[], $2::bigint[]) AS x(code, n)
		 WHERE links.code = x.code`, codes, counts)
	if err != nil {
		c.mu.Lock() // put them back; try again next second
		for code, n := range batch {
			c.pending[code] += n
		}
		c.mu.Unlock()
		c.log.Warn("click flush failed", "error", err)
	}
	return err
}
```

`run` starts one goroutine ticking `Flush` every second on a context that dies with the server, and calls a final `Flush` during shutdown ([[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]) — a stopped server loses nothing, a crashed one loses a second.

## Step 3: what the counter does
<!-- bite: fd152aa8-9909-47f1-a7a6-37aff3173b8f -->

1. **`unnest` turns two arrays into rows.** `unnest(['4c92','4c93'], [287, 3])` is a little table of two rows, and the `UPDATE ... FROM` adds each count to its link. A thousand different links still make one statement.
2. **A fresh map before writing.** Clicks that arrive while the write is happening go into the new map, so none are counted twice or dropped.
3. **A failed write puts its counts back.** Postgres down for a moment means the counts wait in memory and go next second.
4. **One statement per server per second.** 300 clicks a second over 3 servers become 3 statements a second total, not 300 locked row updates.

## Step 3: what a crash costs
<!-- bite: b1d69861-d452-40ff-95f0-dbf81a2013eb -->

Be exact about the trade, because write-behind always loses something.

If a server crashes, it loses the clicks it counted since its last flush: at most one second's worth, on that one server. At 300 clicks a second over 3 servers, that's about 100 clicks. The redirects all happened; only the count is a little low.

That's a fine trade for a click count. It would be a terrible one for money, which is why `Settle` never batches and the ledger is written in the same transaction as the payment.

## Seeing the clicks written behind
<!-- bite: 6da31148-3fa0-49c6-b001-861b4a9b1493 -->

300 clicks a second, and what reaches Postgres.

![300 clicks a second over 3 servers: each server adds clicks in memory and writes them once a second in one UPDATE, so Postgres gets 3 statements a second instead of 300; a server that crashes loses at most its last second, about 100 clicks; one stopped politely flushes first and loses none](../../../images/nh-click-flush.svg)

## Step 4: the redirect now
<!-- bite: 75b209e3-7984-467b-8078-0ff945420ffa -->

With both changes, `Follow` becomes cache-plus-counter, and the redirect handler from Part 1 barely changes:

```go
func (s *Service) Follow(ctx context.Context, code string) (FollowResult, error) {
	found, err := s.find(ctx, code)
	if err != nil {
		return FollowResult{}, err
	}
	if found.Missing {
		return FollowResult{Kind: Missing}, nil // nothing to count: there's no row
	}
	s.clicks.Count(code) // in memory: the redirect must not wait for Postgres
	if found.Disabled || (found.ExpiresAt != nil && !found.ExpiresAt.After(s.now())) {
		return FollowResult{Kind: Ended}, nil // someone did open it: still counted
	}
	return FollowResult{Kind: OK, URL: found.URL}, nil
}
```

A click costs a mutex and a map increment. Made-up codes aren't counted (there's no row to add them to). Clicks on an ended link are: someone did open it, and Mama may want to know the flyers are still being read.

`GET /v2/links/{code}/stats` reads `clicks` from Postgres and says the number may be up to a second behind per server. If Mama ever wants clicks per hour or per area, that's not a counter's job; each click would become an event, as in [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], and a separate store would add them up.

## Step 5: testing
<!-- bite: aa9ee52c-6705-4550-8e0d-bd4990dd2207 -->

Three tests, none of them slow:

1. **`LocalCache`**, with a fake clock: an entry is there at 29 seconds and gone at 31; with a size of 2, using `a` then adding `c` throws out `b`, not `a`.
2. **The click counter**, against a test Postgres (or a fake pool): 5 clicks on one code and 2 on another make one `UPDATE` adding `[5, 2]`; after a failed flush (stop Postgres, or a cancelling context), the next flush carries the same counts.
3. **The route**, through `apptest` with the memory cache store: 10 redirects of one code read the store once; a disabled link answers `410` after its local entry is deleted; an unknown code read twice reaches the store once.

## The Go in this lesson
<!-- bite: 4c170af0-8622-4d6e-b301-0c8ac28df02b -->

1. **`container/list`**: The standard library's doubly-linked list. `MoveToBack` on a hit is what makes the front the least recently used — an LRU is a map plus this list.
2. **Generic `LocalCache[V]`**: One cache implementation for any value type, like `GetOrLoad[T]` in Caching with Redis 1. Go methods still can't take type parameters — the type goes on the struct.
3. **A map swap under a mutex**: `batch := c.pending; c.pending = map[...]` — counts during the write collect in the new map, so nothing is dropped or doubled. The write itself happens unlocked.
4. **`unnest($1::text[], $2::bigint[])`**: pgx sends Go slices as Postgres arrays; `unnest` turns the pair of arrays into rows for one `UPDATE ... FROM`.
5. **A struct for the cached shape** (`Cached` with JSON tags): "missing" must be a *value* to be cacheable — `load` errors are never stored, by design, since a transient database error must not be remembered as truth.

## Your project so far
<!-- bite: 094d8f94-aef3-44b2-9729-9c924d0bdecd -->

```text
mama-put/
└── internal/
    ├── cache/
    │   ├── cache.go               ← GetOrLoadTTL (per-value TTLs); Delete
    │   └── redis.go               ← Del for Delete
    └── links/
        ├── localcache.go          ← NEW: LocalCache[V], an LRU on container/list (1,000 entries, 30 s)
        ├── clicks.go              ← NEW: ClickCounter — counts in memory, flushes once a second with unnest
        └── service.go             ← find(): local → Redis → Postgres; Follow counts behind, checks ended per click
```

Only the new and changed files are shown. The store's per-click `UPDATE` from Part 1 is gone; `Follow` is the cache's reader and the counter's writer.

## Common mistakes
<!-- bite: 27c21052-686e-4dfe-bf30-827bb35c821d -->

1. **Caching the answer instead of the facts.** Cache the link and its end date; decide "ended" per click. A cached "ok" would redirect past the promo's end.
2. **Not caching "missing".** Made-up codes then cost a database read each — exactly what a guesser wants. Negative-cache them, briefly.
3. **One TTL for everything.** A missing code kept an hour hides a brand-new link; a found link kept a minute wastes the cache. TTL by value.
4. **Counting clicks in the request.** One locked row update per click is the queue this lesson removes. Count in memory, write behind.
5. **Pretending the count is exact.** It is a second stale and a crash light. Fine for clicks; never for money.

## Check your understanding
<!-- bite: cdd35d65-4a1b-4a4f-84c0-e7666d9c43ed -->

Try each one before you open the answer.

1. <!-- q: exact id="a6311b13-b199-4027-bcc1-b6c853f3d388" answer="6" -->
   At 300 redirects a second for one minute, over 3 servers, with a 30-second local cache and a 1-hour Redis cache: 18,000 redirects leave how many requests reaching Redis? And Postgres?

   <details><summary>Answer</summary>

   18,000 redirects; each server misses its local cache twice in the minute (once at the start, once when its 30-second copy expires), so Redis is asked 3 × 2 = 6 times. Redis keeps the link for an hour, so Postgres is asked once. Without the local level, all 18,000 would land on one Redis key.

   </details>

2. <!-- q: open id="81caa818-6b87-47d1-a212-8902ef7500d0" -->
   Why does the cache store the link's `ExpiresAt` instead of the answer "ok"?

   <details><summary>Answer</summary>

   Because "ended" is a fact about *now*, not about the link. Cached as a fact and checked per click, a promo ending at 18:00 ends at 18:00 sharp. Cached as the answer "ok" for an hour, it would keep redirecting until 19:00 — the cache would be deciding, and caches must only show.

   </details>

3. <!-- q: mcq id="bfab16fe-5a1b-42ab-b581-0ee1d8218c6b" -->
   Why is a missing code cached for 60 seconds in Redis but a found link for an hour?

   - [ ] Because missing codes are more important
   - [x] A made-up code stays made-up, but a brand-new link must not stay hidden behind an old "missing" for an hour
   - [ ] Redis charges more for missing keys
   - [ ] To match the local cache's 30 seconds

   <details><summary>Answer</summary>

   The middle one. Negative caching exists to stop guessers reaching Postgres — a minute of that protection is plenty per code. A found link, meanwhile, is read constantly, so it earns the long TTL. `GetOrLoadTTL` chooses per value.

   </details>

4. <!-- q: open id="92d8a570-1e2c-4bf8-a8d1-4f4401ec639a" -->
   One server crashes at the busiest second: 300 clicks a second across 3 servers. How many clicks does the count lose, and why is that acceptable here but not for payments?

   <details><summary>Answer</summary>

   At most one second's worth on that server: about 100 clicks (300 ÷ 3). The redirects happened; only the tally is low, and `GET /stats` already says the number may lag. For money this trade is the other way round: `Settle` and the ledger write in the same transaction as the payment, because a lost ₦3,000 is not a rounding error anyone accepts.

   </details>

5. <!-- q: open id="56b5f738-322a-4fec-b87e-a5d5a5423f53" -->
   The flush `UPDATE` fails because Postgres restarted. What happens to those counts — and what does the redirect path notice?

   <details><summary>Answer</summary>

   `Flush` puts the whole batch back into `pending` under the mutex and logs a warning, so the next second's flush carries them (plus whatever arrived meanwhile). The redirect path notices nothing: `Count` is a map increment that already returned long before. That separation — fast path never waits, slow path retries — is the point of writing behind.

   </details>

## Practice
<!-- bite: d95a611f-a20b-4517-9f72-736e1d4d9c74 -->

1. Write `localcache_test.go`: expiry at the boundary with a fake clock, LRU eviction order (size 2: set a, set b, get a, set c → b evicted, a kept), and `Delete`.
2. Add `Delete` to the cache package and its memory store, then the disable path: disable a link, check this server answers 410 at once and a second server (another `Service`, same fake stores) answers 410 within its local TTL.
3. Write the counter test against test Postgres: count 5 and 2, flush, check `clicks` is 5 and 2; cancel the flush context, count 3 more, flush again, check 8 — nothing lost, nothing doubled.
4. Add the stats route with its "up to a second behind" field, and a test that a click counted in memory but not yet flushed is not in the stats until a flush runs.
5. (From Part 1's leftovers) make the kitchen screen's pub/sub tell every server to drop a disabled link's local entry at once — a `link.disabled` event on the `kitchen` channel, handled in [[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]]' listener shape. Optional, and worth arguing about whether 30 seconds matters here.

**Done when** the promo minute runs as pictured — Redis asked single-digit times, Postgres once, three statements a second for clicks; killing one server mid-minute loses at most its last second of counts and nothing else; a guessed code costs one store read per server and then nothing; and `make test` passes.

## Before moving on
<!-- bite: 12615685-b736-4e70-844f-f692e4e67756 -->

The hot link is now the cheapest link on the system: answered from each server's own memory, backed by Redis, backed by Postgres once, with "not found" cached like any other answer and clicks written once a second in a single statement. The flyer can go to print.

One screen still only listens. Ada wants to *talk* to her rider, and he to her — that needs both directions on one connection.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/051-websockets-1|WebSockets 1: A Chat Between Ada and Her Rider]]. Checks before the upgrade, a checked message protocol, messages stored once and numbered in order, and heartbeats that find dead phones.

## Related
<!-- bite: 7d33234c-0f63-4909-bdeb-2ebd0695c779 -->

- [[backend/frameworks/net-http/05-what-real-products-need/047-short-links-1|Previous: Short Links 1: Codes, Redirects and Safe Destinations]]
- [[backend/frameworks/net-http/05-what-real-products-need/051-websockets-1|Next: WebSockets 1: A Chat Between Ada and Her Rider]]
- [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]] — `GetOrLoad`, extended here with per-value TTLs
- [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|The same lesson in Express]] — a hand-written `Map` LRU and `setInterval` flush

## About this lesson
<!-- bite: 1f6dfa8d-4040-4830-9089-4ca9dcc2b83f -->

- **Not run yet:** written on 2026-12-11 from the Express version, in Go, without running the code. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Intermediate to Advanced. Lesson 48, part 2 of 2 on short links, in [[backend/frameworks/net-http/index|net/http]]. Covers two-level caching (a per-server LRU in front of Redis), caching the link's facts rather than the answer, negative caching with a shorter TTL, and write-behind click counting — one `unnest` update a second per server, losing at most a second on a crash, on purpose. Written for Go 1.24 or later and pgx v5.
- **History:** planned from the Express lesson list on 2026-12-10 as a stub; written on 2026-12-11.
