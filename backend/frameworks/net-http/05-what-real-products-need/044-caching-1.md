---
id: 5da6b177-4ba4-467b-a1ba-77132e0cdd3d
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

Every phone that opens the app asks for the same menu, and Postgres works out the same answer hundreds of times a minute. How do we answer from a copy — without ever believing a copy that has stopped being true?

## Before you start
<!-- bite: cfe0e332-216d-4764-a065-164a5b0c5199 -->

You should have:

1. Finished [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]], with Redis running for the queue.
2. Met [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Listing 1]]' `ListQuery`, [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-2|Authorization 2]]' role-based views, and [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]]' rate limiter.

After this lesson you will be able to:

1. Decide what to cache, for how long, and what must never be decided from a cached value.
2. Run a second Redis set up as a cache, and talk to it with go-redis, so a slow or broken cache only makes the app slower, never broken.
3. Write a cache-aside helper that turns a stampede into one query with `singleflight`.
4. Cache at the right layer: data below the presenter, never a whole response with a view in it.
5. Fail open: when the cache Redis is down or slow, the app gets slower, never broken.

## What a cache is
<!-- bite: 1c17afc7-8c8b-4b09-af26-4fbad46c9e91 -->

**A cache is a place to keep a copy of an answer you've already worked out, so the next person who asks gets the copy instead of making you work it out again.** The menu that every phone asks for at lunchtime is the same forty dishes each time; a cache turns hundreds of identical database queries into one. The hard part isn't keeping copies. It's knowing when a copy has become wrong.

This is part 1 of 2 on caching. Here we decide what may be cached, run a second Redis built for copies, and write the cache-aside helper. Part 2 clears whole families of keys with generations, adds HTTP caching for phones, and shares the rate limits across servers.

## Where we stopped
<!-- bite: 83a4ffae-4017-458f-aafc-0582434ea288 -->

Count the menu requests. Every phone that opens the app asks for `GET /v2/menu`. Each time, Postgres reads the dishes, counts them for `meta.total`, sorts them, and we turn them into JSON. At 12:30, with a few hundred customers looking, that's the same query, with the same answer, hundreds of times a minute.

Postgres can handle it today. But it's work for nothing, it makes every other query (placing orders, which matter more) wait in line behind it, and the day Mama is featured on a food blog, it won't handle it.

## Think of it like this
<!-- bite: da183bd8-bd24-4f67-95ea-c5fe8f78c6f5 -->

Ada asks Mama "how much is jollof?". Mama checks her notebook: ₦1,500. Bayo asks the same. Mama checks the notebook again. Then Chidi.

So Mama writes the prices on a board by the counter. Now nobody asks her; they read the board.

But when Mama changes the price of jollof, she must remember to change the board. If she forgets, the board lies.

The board is the cache. Rubbing it out and writing it again is **invalidation**, and forgetting to do that is the bug every cache has at least once.

**Where the picture stops working.** Mama's board shows one thing for everyone. Our cache must be careful when different people should see different answers (the kitchen sees `portionsLeft`; customers don't). Copy the wrong person's answer, and Ada sees things only staff should.

## Terms used in this lesson
<!-- bite: 82a9fe7e-3395-4ed0-b941-0a3ecf8601a2 -->

1. **Cache hit** and **cache miss**: A hit means the answer was in the cache. A miss means it wasn't, so we work it out and usually store it.
2. **TTL**: This stands for **time to live**. It's how long a cached copy is kept before Redis deletes it by itself.
3. **Stale**: A cached copy is stale when the real answer has changed but the copy hasn't.
4. **Invalidation**: This is removing or replacing a cached copy because the real data changed.
5. **Cache-aside**: This is the most common way to cache: look in the cache; on a miss, read the database, store the result, return it. The app manages the cache; the database doesn't know it exists.
6. **Stampede**: This is when a popular cached copy expires and many requests miss at the same moment, all running the same expensive query together.
7. **Eviction**: This is Redis deleting keys to make room when its memory is full.
8. **Fail open**: This means that when the cache breaks, the app carries on without it. ([[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]' checks fail *closed*; a cache must fail *open*.)
9. **HTTP caching**: This is caching done by the client or a proxy, guided by headers like `Cache-Control` and `ETag`, so some requests never reach us, or get a tiny answer.

## Step 1: what to cache, and how stale is OK
<!-- bite: 751b3712-0882-4c5a-b2c4-2e1cd897a9d7 -->

A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago". So the question for each thing is: **how old an answer can we live with?**

| Data | Read often? | Changes | Can be stale for | Cache? |
|---|---|---|---|---|
| Dish names, prices, photos | Very | A few times a day | Seconds, if edits clear it | Yes |
| `portionsLeft` | Very | Every order | About 10 seconds | Yes, with a short TTL |
| One customer's orders | A little | Often | Not at all | No |
| An order's payment status | Sometimes | Once | Not at all | No |
| The OpenAPI spec | Rarely | Every deploy | Until the next deploy | Already in the program ([[backend/frameworks/net-http/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]]) |

The tricky one is `portionsLeft`. It changes every time someone orders. If the cache says "3 left" when really there's 1, is that dangerous?

No, and the reason is important. **The cache can show an old number; the order can't use one.** Placing an order runs [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]' guarded `UPDATE ... WHERE portions_left >= $2` on the real database. If the cached menu said 3 and there's really 1, Ada's order for 2 is refused correctly, with `not-enough-portions`. The cache is for *looking*; the database is for *deciding*. Never let a cached value make a decision that matters, like "is this allowed" or "is there enough".

So: cache the menu, with a short TTL (10 seconds), and clear it straight away when staff edit a dish. Orders aren't cached at all.

## What to install
<!-- bite: 74414545-527e-4f6e-877a-2d4412f106da -->

**A second Redis, for the cache.** [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] set the queue's Redis to `noeviction`: when memory is full, refuse new data, never delete old. That's right for jobs and wrong for a cache. A full cache *should* throw away the least-used copies; they can always be worked out again. One Redis server has one eviction policy, so the cache gets its own:

```bash
docker run -d --name mama-put-cache -p 6380:6379 redis:7 \
  redis-server --maxmemory 128mb --maxmemory-policy allkeys-lru --save ""
```

1. **`--maxmemory 128mb`**: never use more than this.
2. **`--maxmemory-policy allkeys-lru`**: when full, delete the **l**east **r**ecently **u**sed keys.
3. **`--save ""`**: don't write to disk. If the cache restarts empty, that's fine; it fills up again in a few seconds.

That's the general rule: **keep things you can't lose apart from things you can.** Queues and rate-limit counters in one Redis; cached copies in another.

In `.env`:

```text
CACHE_REDIS_URL=redis://localhost:6380/0
```

**The Go packages:** go-redis, the Redis client almost every Go project uses, and `singleflight` from the Go team:

```bash
go get github.com/redis/go-redis/v9
go get golang.org/x/sync/singleflight
```

## Step 2: a cache-aside helper
<!-- bite: 139ded03-9903-42c2-969a-82c3e9f06bff -->

The cache needs three operations: get a value, set a value with a TTL, and add one to a counter (step 4 is what that's for). Declared as an interface, so tests can use a map:

`internal/cache/cache.go`:

```go
// Package cache keeps copies of answers. A broken cache makes the app slower, never broken.
package cache

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"math/rand/v2"
	"time"

	"golang.org/x/sync/singleflight"
)

// Store is what the cache needs from Redis. ErrMiss means "not there".
type Store interface {
	Get(ctx context.Context, key string) ([]byte, error)
	Set(ctx context.Context, key string, value []byte, ttl time.Duration) error
	Incr(ctx context.Context, key string) error
}

var ErrMiss = errors.New("cache miss")

type Cache struct {
	store   Store
	log     *slog.Logger
	loading singleflight.Group
}

func New(store Store, log *slog.Logger) *Cache { return &Cache{store: store, log: log} }

// GetOrLoad returns the cached value for key, or runs load, caches its result and returns it.
func GetOrLoad[T any](ctx context.Context, c *Cache, key string, ttl time.Duration,
	load func(context.Context) (T, error)) (T, error) {

	if b, err := c.store.Get(ctx, key); err == nil {
		var v T
		if json.Unmarshal(b, &v) == nil {
			return v, nil
		}
	} else if !errors.Is(err, ErrMiss) {
		c.log.Warn("cache read failed, using the database", "key", key, "error", err)
	}

	// Everyone missing this key right now waits for ONE load.
	v, err, _ := c.loading.Do(key, func() (any, error) {
		loadCtx := context.WithoutCancel(ctx) // one impatient caller mustn't cancel everyone's load
		v, err := load(loadCtx)
		if err != nil {
			return v, err
		}
		if b, err := json.Marshal(v); err == nil {
			jitter := rand.N(ttl/10 + 1)
			if err := c.store.Set(loadCtx, key, b, ttl+jitter); err != nil {
				c.log.Warn("cache write failed", "key", key, "error", err)
			}
		}
		return v, nil
	})
	if err != nil {
		var zero T
		return zero, err
	}
	return v.(T), nil
}

// Generation is the current number for a family of keys (step 4).
func (c *Cache) Generation(ctx context.Context, family string) string {
	b, err := c.store.Get(ctx, "gen:"+family)
	if err != nil {
		if !errors.Is(err, ErrMiss) {
			c.log.Warn("cache generation read failed", "family", family, "error", err)
		}
		return "0"
	}
	return string(b)
}

// Bump starts a new generation, so every old key in the family is never read again.
func (c *Cache) Bump(ctx context.Context, family string) {
	if err := c.store.Incr(ctx, "gen:"+family); err != nil {
		c.log.Error("cache bump FAILED, stale data possible until TTL", "family", family, "error", err)
	}
}
```

And the Redis side, `internal/cache/redis.go`:

```go
package cache

import (
	"context"
	"errors"
	"time"

	"github.com/redis/go-redis/v9"
)

type Redis struct{ rdb *redis.Client }

// NewRedis connects with short timeouts: a slow cache is worse than no cache.
func NewRedis(url string) (*Redis, error) {
	opt, err := redis.ParseURL(url)
	if err != nil {
		return nil, err
	}
	opt.DialTimeout = 200 * time.Millisecond
	opt.ReadTimeout = 200 * time.Millisecond
	opt.WriteTimeout = 200 * time.Millisecond
	opt.PoolTimeout = 200 * time.Millisecond
	opt.MaxRetries = 1
	return &Redis{rdb: redis.NewClient(opt)}, nil
}

func (r *Redis) Get(ctx context.Context, key string) ([]byte, error) {
	b, err := r.rdb.Get(ctx, key).Bytes()
	if errors.Is(err, redis.Nil) {
		return nil, ErrMiss
	}
	return b, err
}

func (r *Redis) Set(ctx context.Context, key string, value []byte, ttl time.Duration) error {
	return r.rdb.Set(ctx, key, value, ttl).Err()
}

func (r *Redis) Incr(ctx context.Context, key string) error { return r.rdb.Incr(ctx, key).Err() }

func (r *Redis) Close() error { return r.rdb.Close() }
```

Three protections are built in, each for a real failure.

**1. Redis down means slower, not broken.** If a read fails, `GetOrLoad` logs it and carries on as if it were a miss, so we go to Postgres. If a write fails, we log it and still return the value. The 200 ms timeouts mean a struggling Redis costs at most a fifth of a second, not a hung request. `redis.Nil` is go-redis's way of saying "no such key"; `Get` turns it into our own `ErrMiss`, so nothing above this file knows about go-redis. A cache must **fail open**. (Compare the queue Redis from [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]], which must *not*: a lost job is lost work.)

**2. A stampede becomes one query.** Picture 12:30. The menu's copy expires. In the next 50 milliseconds, 200 requests miss. Without care, that's 200 identical queries hitting Postgres at once, at its busiest moment. `singleflight.Group` is the Go team's answer: `Do(key, fn)` runs `fn` for the first caller with that key, and every other caller with the same key, while the first is still running, **waits for the same result**. One query instead of 200. (This is per process. With three servers, at most three queries, which is fine.)

There's a trap inside it, and `context.WithoutCancel` is the fix. The first caller's `fn` runs on behalf of everyone waiting. If it used the first caller's context and *that* customer closed their app, the load would be cancelled, and all 199 others would get "context canceled" too. So the load runs on a context that keeps the values (the logger, the request ID) but can't be cancelled by one impatient caller. [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]] used the same tool for the same reason.

**3. Jitter spreads out expiry.** Cache 50 things at the same moment with the same TTL, and they all expire at the same moment too: 50 misses together. A random extra, up to a tenth of the TTL, spreads them out.

**Why `GetOrLoad[T]` is a function, not a method.** You might expect `c.GetOrLoad[menu.Dish](...)`. Go doesn't allow it: **methods can't have their own type parameters**. A type can be generic (`type List[T any] struct`), and its methods can use `T`, but a method on a non-generic type can't introduce a new one. So the generic part is a plain function that takes the `*Cache` as its first argument. It reads a little differently, and it's the normal Go way.

## Seeing a stampede become one query
<!-- bite: d6dbd724-0e74-4396-a784-fb62f91586fd -->

What `singleflight` buys at 12:30, when the menu copy expires in front of three hundred phones.

![Cache-aside for the menu: look in the cache Redis; a hit returns at once; on a miss, one load per server reads Postgres while the others wait for it, then stores the answer for 10 seconds plus jitter. Three hundred misses over three servers are at most three Postgres queries. If Redis is down the read falls straight through to Postgres — slower, never broken](../../../images/nh-cache-aside.svg)

## Step 3: cache at the right layer
<!-- bite: 24be213c-4f8b-484c-8cd4-171fc76f2fcf -->

Where does the cache go? Not around the whole HTTP response. Remember who sees what: the kitchen sees `portionsLeft` and customers don't ([[backend/frameworks/net-http/04-who-can-do-what/029-authorization-2|Authorization 2]]), and v1 and v2 have different shapes ([[backend/frameworks/net-http/03-designing-the-api-properly/021-versioning-1|Versioning 1]]). Cache whole responses, and one day a cook's response lands in the cache and every customer sees the stock levels.

So we cache the **data**, in the menu service, and let the presenters (which know about versions and views) run *after* the cache, on every request:

```text
request → handler → presenter(version, view) ← menu.Service → cache → store → Postgres
                                                  ↑ cached here: the same dishes for everyone
```

In `internal/menu/service.go`:

```go
const menuTTL = 10 * time.Second

type Service struct {
	store Store
	cache *cache.Cache
}

func listKey(gen string, q ListQuery) string {
	b, _ := json.Marshal(q)
	sum := sha256.Sum256(b)
	return "menu:" + gen + ":list:" + base64.RawURLEncoding.EncodeToString(sum[:12])
}

func (s *Service) List(ctx context.Context, q ListQuery) (Page, error) {
	gen := s.cache.Generation(ctx, "menu")
	return cache.GetOrLoad(ctx, s.cache, listKey(gen, q), menuTTL, func(ctx context.Context) (Page, error) {
		return s.store.List(ctx, q)
	})
}

func (s *Service) Get(ctx context.Context, id int64) (Dish, error) {
	gen := s.cache.Generation(ctx, "menu")
	key := "menu:" + gen + ":dish:" + strconv.FormatInt(id, 10)
	return cache.GetOrLoad(ctx, s.cache, key, menuTTL, func(ctx context.Context) (Dish, error) {
		return s.store.Find(ctx, id)
	})
}

func (s *Service) Add(ctx context.Context, in NewDish) (Dish, error) {
	d, err := s.store.Add(ctx, in)
	if err != nil {
		return Dish{}, err
	}
	s.cache.Bump(ctx, "menu")
	return d, nil
}

// Update, Remove, SetPhoto and SetProcessedPhoto: the same. Write, then Bump.
```

(`Page` is whatever [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Listing 1]]' `List` returns: the dishes and the total. `NewService` takes the `*cache.Cache`; `run` and [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]]' worker both build one from `CACHE_REDIS_URL`, because the worker's processed photos must bump too.)

A few things to see:

1. **Each different query is a different answer**, so each gets its own key. The query is turned into JSON, hashed, and the first 12 bytes of the hash keep the key a sensible length. And `q` has already been checked by [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Listing 1]]' `Query` reader, so there's a limited set of shapes. **Never build cache keys from raw, unchecked input**: an attacker sending a million random query strings would fill the cache with a million useless keys and push out the useful ones.
2. **Nothing about *who* is asking goes in the key, or comes out of the store.** The view (kitchen or customer) is chosen by the presenter, after the cache. If a query ever depended on the caller (say, "dishes I've favourited"), it would need the user ID in the key, or, better, not be cached in this shared way at all.
3. **Errors aren't cached.** If `Find` returns `ErrDishNotFound`, `GetOrLoad` returns the error and stores nothing, so the next request asks again. (Caching "not found" for a few seconds is called **negative caching**, and it helps when attackers ask for missing IDs on purpose. Add it only when you need it.)
4. **The domain `Dish` is cached as JSON**, with Go's own field names, since it has no `json` tags ([[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]). That's fine: it's our internal copy, read back by the same program. But if a deploy renames a field, the copies made by the *old* program decode with that field empty. Our 10-second TTL makes that harmless; for long TTLs, put a version in the key prefix (`menu:v2:...`) and change it when the type changes.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/045-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]].

## The Go in this lesson
<!-- bite: b5641c41-0e47-4350-ba79-8ad0d199a901 -->

1. **`singleflight.Group`** and **`g.Do(key, fn)`**: Runs `fn` once per key at a time; callers that arrive while it's running wait and share its result. It returns the value, the error, and whether the result was shared.
2. **Methods can't have type parameters**: so `GetOrLoad[T]` is a function taking `*Cache`. Go infers `T` from the `load` function, so the call is just `cache.GetOrLoad(ctx, s.cache, key, ttl, load)`.
3. **`v.(T)`**: `Do` returns `any`; the type assertion turns it back into a `T`. It can't fail here, because only our `load` puts values in.
4. **`var zero T; return zero, err`**: The zero value of a type parameter, for the error path.
5. **`rdb.Get(ctx, key).Bytes()`** and **`redis.Nil`**: Every go-redis command returns a command value; `.Bytes()`, `.Int64()` or `.Err()` give its result. `redis.Nil` is the error for "no such key", which our `Store.Get` turns into `ErrMiss` so nothing above the cache package knows go-redis exists.

## Check your understanding
<!-- bite: 62b4e796-0a74-4a1c-8612-1ed5d2e2ccc2 -->

Try each one before you open the answer.

1. <!-- q: open id="43bedc46-96f2-427f-86c9-6c7ca1a91bbb" -->
   The cached menu says 3 portions of jollof are left; really there's 1. Ada orders 2. What happens, and why is that safe?

   <details><summary>Answer</summary>

   The order runs the guarded `UPDATE ... WHERE portions_left >= 2` against Postgres, which has 1, so no row changes and Ada gets `not-enough-portions`. It's safe because the cache is only used for *showing* the menu; placing an order decides from the database. The cache can show an old number — the order can't use one.

   </details>

2. <!-- q: open id="e91db542-4c56-49cb-a326-0039d104a91d" -->
   200 requests miss the menu at once, on one server. How many Postgres queries run? What if the first request's customer closes the app half-way through the load?

   <details><summary>Answer</summary>

   One: `singleflight` lets the first request load and makes the other 199 wait for its result (three servers would mean at most three queries). The load runs with `context.WithoutCancel`, so the first customer leaving doesn't cancel it — everyone still gets the menu. One impatient caller mustn't cancel 199 people's lunch.

   </details>

3. <!-- q: open id="db0cbe86-6138-45b4-8ec1-0a629800200f" -->
   Why does the kitchen's menu not leak to customers, when both read from the same cache?

   <details><summary>Answer</summary>

   Because the cache holds the same dishes for everyone, with no view in them. The presenter runs *after* the cache, on every request, and only adds `portionsLeft` when the caller may write the menu. Cache whole responses and one day a cook's answer lands in the cache for every customer to see.

   </details>

4. <!-- q: mcq id="6206c83d-9663-4424-a4b1-07f4fc6b45db" -->
   Why does the cache get its own Redis, separate from the queue's?

   - [ ] Because one Redis is too small for both
   - [x] One server has one eviction policy: the cache must evict copies under memory pressure, the queue must refuse new work instead of losing jobs
   - [ ] So the cache can be on a different port for luck
   - [ ] Because go-redis needs two clients

   <details><summary>Answer</summary>

   `noeviction` is right for the queue (a lost job is lost work) and wrong for a cache (a full cache should throw away its least-used copies — they can always be reloaded). Same reasoning puts rate-limit counters with the queue, in Part 2: things you can't lose apart from things you can.

   </details>

5. <!-- q: open id="033c6e52-22fe-4edd-8700-8c83d926bbda" -->
   An attacker sends a million different `?search=` strings. Why doesn't that fill the cache with junk — and what rule does it teach about cache keys?

   <details><summary>Answer</summary>

   Keys are built from the *validated* `ListQuery` (parsed, checked, bounded by Listing 1's reader), turned to JSON and hashed — not from the raw URL. Random strings mostly fail validation or collapse onto a limited set of query shapes. The rule: never build cache keys from raw, unchecked input, or an attacker decides what your cache remembers.

   </details>

## Before moving on
<!-- bite: 3dd4a6e5-8b20-439a-8bb1-c233374dc959 -->

The menu now comes from a copy: decided what may be cached and how stale is acceptable, a second Redis that may throw copies away, and a cache-aside helper that fails open and turns stampedes into one query per server. What it doesn't do yet is stay honest when the data *changes* — and phones still fetch the whole menu to learn nothing changed.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/045-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]. Generations that clear a whole family of keys with one `INCR`, ETags and 304s, and rate limits shared across every server.

## Related
<!-- bite: 82b267fe-d69e-47b3-815b-d438545ade00 -->

- [[backend/frameworks/net-http/05-what-real-products-need/043-payments-and-webhooks-5|Previous: Payments and Webhooks 5: Reconciling with Paystack Every Morning]]
- [[backend/frameworks/net-http/05-what-real-products-need/045-caching-2|Next: Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]
- [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the guarded `UPDATE` that makes stale counts safe
- [[backend/frameworks/express/05-what-real-products-need/043-caching-1|The same lesson in Express]] — ioredis and an in-flight map, instead of `singleflight`

## About this lesson
<!-- bite: 21fc2f6f-ebb4-4fa6-806e-932d20dee5a2 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Advanced. Lesson 44, part 1 of 2 on caching, in [[backend/frameworks/net-http/index|net/http]]. Covers what to cache and how stale is acceptable (the cache shows, the database decides), a second Redis with `allkeys-lru` apart from the queue's `noeviction`, a fail-open cache-aside helper with short timeouts and TTL jitter, stampede protection with `singleflight` and `context.WithoutCancel`, generic helpers as functions, keys from validated queries, and caching data below the presenter. Written for Go 1.24 or later, go-redis v9 and Redis 7.
- **History:** split from the old lesson *Caching with Redis* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its project tree, mistakes and practice stay in [[backend/frameworks/net-http/05-what-real-products-need/045-caching-2|Caching with Redis 2]].
