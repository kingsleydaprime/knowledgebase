---
id: efb45084-dc04-4bc9-b979-eec85ce177ab
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

Mama changes the price of jollof. Somewhere in Redis are a hundred cached menu answers containing the old price. How do we make every one of them unreachable — in one step, without finding them?

## Before you start
<!-- bite: 09a7d688-7c44-4d85-abd1-95ef5f0880b5 -->

You should have:

1. Finished [[backend/frameworks/net-http/05-what-real-products-need/044-caching-1|Caching with Redis 1]], with the cache-aside helper, its `Generation` and `Bump`, and the menu cached below the presenter.
2. The rate limiter from [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]] — the per-server one this lesson finally shares.

After this lesson you will be able to:

1. Invalidate a whole family of keys with a generation number, written to the database first.
2. Send `ETag` and `Cache-Control`, so phones sometimes don't even need the body.
3. Share rate-limit counts across servers in the queue's Redis, with the in-memory buckets as fallback.
4. Say, from a list on the wall, what the cache must never hold.

## What staying honest with a cache is
<!-- bite: 6bf2e3b5-dbcb-4657-8f62-90b2a26e8277 -->

**Staying honest with a cache means a copy is never trusted past the moment the truth changed — either because the change made the copy unreachable (a new generation), or because its TTL ran out.** Invalidation on purpose, expiry as the backstop: when a bump fails, at most one TTL of stale data can ever be wrong. And HTTP gets the same honesty: `ETag` and `Cache-Control` tell phones and proxies exactly how long an answer may be believed.

This is part 2 of 2 on caching. Part 1 made copies; here copies learn to die on time, phones learn to revalidate, and the rate limits stop being per-server.

## Where we stopped
<!-- bite: 33831d87-1490-490d-896e-d4dec3a3f1dd -->

Caching with Redis 1 ended with the menu cached for 10 seconds and staff edits bumping a generation that nothing read yet. The copies are fast. They are also, after the next price change, quietly wrong — in a hundred keys nobody can list. This lesson makes them unreachable, and gives phones a way to skip the body entirely.

## Step 4: keeping it honest, with generations
<!-- bite: 58bf9213-9c90-4120-b7da-4f5b65dd202c -->

Now the hard part, the one in the famous joke ("there are only two hard things in computer science: cache invalidation and naming things").

When Mama changes the price of jollof, which keys must go? `menu:...:dish:1`, obviously. But also *every* list that contains jollof: page 1, page 1 sorted by price, the search for "rice", the filter for "under ₦2,000"... We don't know which of those exist, and searching Redis for them (`KEYS menu:*`) is slow and blocks Redis for everyone while it runs.

So we don't find them. We make them unreachable. Every menu key has a **generation number** in it: `menu:7:list:...`. When anything on the menu changes, `Bump(ctx, "menu")` adds one to the generation, with Redis's `INCR`. Now every request builds keys starting `menu:8:`, which don't exist yet, so they miss and load fresh data. The old `menu:7:` keys are never read again, and quietly expire within 10 seconds (or get evicted, because nobody uses them).

One `INCR`, and the whole menu cache is new. It costs one extra tiny Redis read per request (the generation), which is worth it.

The order of things in `Add` matters: **write to the database first, then bump.** Bump first, and a request in between could load the *old* data under the *new* generation and keep it for 10 seconds.

And what if the bump fails, because the cache Redis is down at that moment? The old data stays until its TTL runs out: at most 10 seconds of stale menu. That's why the TTL exists even though we invalidate: it's the backstop that limits how wrong the cache can ever be. **Always set a TTL**, even on things you invalidate by hand.

Placing an order changes `portionsLeft` but doesn't bump the generation. That's the choice from step 1: at lunch, bumping on every order would empty the cache every few seconds, and the cache would do nothing. Ten seconds of slightly old portion counts is the price, and the guarded `UPDATE` makes it safe to pay.

## Seeing a generation turn over
<!-- bite: 147d6f5f-6eda-4f49-b50f-3fab4368e646 -->

One `INCR`, and every `menu:7:` key in Redis is unreachable — without finding any of them.

![Invalidation with generations: requests read keys under menu generation 7; staff change the jollof price, the write goes to Postgres first, then bump makes the generation 8, so every new request builds menu:8 keys, misses, and loads the new price. The old menu:7 keys are never read again and expire within the TTL](../../../images/nh-generations.svg)

## Step 5: HTTP caching, so phones don't even ask
<!-- bite: 25befb06-a7cb-4f1e-8a99-22a257829fd2 -->

Redis saves Postgres the work. HTTP caching can save the *request*, or at least its body.

**`ETag` and 304.** An `ETag` is a short fingerprint of a response's body. When the phone asks again, it sends `If-None-Match: <that fingerprint>`. If the new body has the same fingerprint, we answer **304 Not Modified** with no body, and the phone uses the copy it has. On a slow mobile connection, 200 bytes of headers instead of 20 KB of menu is a real difference.

Express adds ETags to every JSON response by itself. Go's server doesn't (it does for files served with `http.ServeContent`, like [[backend/frameworks/net-http/04-who-can-do-what/031-security-2|Security 2]]' photos, but not for what you write yourself). So `httpx` gets one more writer, in `internal/httpx/json.go`:

```go
// WriteCacheable writes a success like WriteData, with an ETag, and answers 304
// when the client already has exactly this body.
func WriteCacheable(w http.ResponseWriter, r *http.Request, data, meta any, cacheControl string) error {
	body, err := json.Marshal(envelope{Data: data, Meta: meta})
	if err != nil {
		return fmt.Errorf("encode response: %w", err)
	}
	sum := sha256.Sum256(body)
	etag := `"` + base64.RawURLEncoding.EncodeToString(sum[:12]) + `"`

	h := w.Header()
	h.Set("ETag", etag)
	h.Set("Cache-Control", cacheControl)
	h.Add("Vary", "Authorization")

	if match := r.Header.Get("If-None-Match"); match != "" && strings.Contains(match, etag) {
		w.WriteHeader(http.StatusNotModified)
		return nil
	}
	h.Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	w.Write(body)
	return nil
}
```

The menu's `list` and `get` handlers use it instead of `WriteData` and `WriteList`.

1. **The fingerprint is a hash of the body bytes**, so the same answer always has the same ETag, on any server, after any restart.
2. **The 304 still carries `ETag`, `Cache-Control` and `Vary`**, as the HTTP rules require, but no body and no `Content-Type`.
3. **`Vary: Authorization`**: the kitchen and customers get different bodies from the same URL. `Vary` tells every cache in between that the answer depends on that header, so a copy made for one token is never handed to a request with another.

This saves bandwidth, not our work: we still build the body to fingerprint it. The Redis cache is what saves our work. Together, a lunchtime menu refresh is one Redis read, a hash, and 200 bytes on the wire.

**`Cache-Control`** tells clients and proxies how long they may reuse a response without asking at all. The menu handler chooses:

```go
func cacheControlFor(r *http.Request) string {
	if _, ok := auth.IdentityFrom(r.Context()); ok {
		return "private, max-age=0, must-revalidate"
	}
	return "public, max-age=10"
}
```

1. **`public, max-age=10`** for logged-out visitors: anyone (the phone, a CDN in front of us) may reuse this for 10 seconds without asking.
2. **`private, max-age=0, must-revalidate`** when someone is logged in: only their own device may keep it, never a shared proxy, and it must ask (with `If-None-Match`) every time. The 304 makes asking cheap.

And for anything personal (orders, payments, `/v2/auth`), send `Cache-Control: no-store`. A shared computer at a cyber café shouldn't keep Ada's order history on its disk. One tiny middleware, `httpx.NoStore`, sets it; wrap the orders, payments and auth handlers' `Register` muxes with it, or add it in each `Register`.

```bash
curl -si localhost:8080/v2/menu | grep -E '^(HTTP|Etag|Cache-Control)'
# HTTP/1.1 200 OK
# Cache-Control: public, max-age=10
# Etag: "Zr8Kq2mM1xQh3Ylf"

curl -si localhost:8080/v2/menu -H 'If-None-Match: "Zr8Kq2mM1xQh3Ylf"' | head -1
# HTTP/1.1 304 Not Modified
```

## Step 6: rate limits, shared at last
<!-- bite: f4650648-4211-4c31-8b38-a86758a929ae -->

[[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]] left a known weakness: the buckets live in each server's memory, so three servers means triple the limit, and a restart resets everyone. Now that Redis is running, the counts can live there.

Which Redis? The **queue** one, from [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]], not the cache. Rate-limit counters must not be evicted to make room: evict an attacker's counter and they get a fresh five guesses. They expire by themselves when their window ends, so they don't pile up.

The simplest shared limit is a **fixed window**: count requests per caller per minute, in a key that expires at the end of the minute. `internal/httpx/redislimit.go`:

```go
// RedisLimit allows `limit` requests per `window` for each key, shared by every server.
type RedisLimit struct {
	rdb      *redis.Client
	prefix   string
	limit    int64
	window   time.Duration
	fallback *Limiters // used when Redis can't be reached
}

func NewRedisLimit(rdb *redis.Client, prefix string, limit int64, window time.Duration, fallback *Limiters) *RedisLimit {
	return &RedisLimit{rdb: rdb, prefix: prefix, limit: limit, window: window, fallback: fallback}
}

func (l *RedisLimit) key(id string) string {
	slot := time.Now().Unix() / int64(l.window.Seconds())
	return fmt.Sprintf("rl:%s:%s:%d", l.prefix, id, slot)
}

// Take counts one request. It says whether it's allowed, and how long to wait if not.
func (l *RedisLimit) Take(ctx context.Context, id string) (bool, time.Duration) {
	key := l.key(id)
	var count *redis.IntCmd
	_, err := l.rdb.TxPipelined(ctx, func(p redis.Pipeliner) error {
		count = p.Incr(ctx, key)
		p.ExpireNX(ctx, key, l.window)
		return nil
	})
	if err != nil {
		return l.fallback.For(id).Allow(), l.fallback.RetryAfter()
	}
	if count.Val() > l.limit {
		return false, l.untilNextWindow()
	}
	return true, 0
}

// Used says how many have been counted in this window, without counting one.
func (l *RedisLimit) Used(ctx context.Context, id string) int64 {
	n, err := l.rdb.Get(ctx, l.key(id)).Int64()
	if err != nil && !errors.Is(err, redis.Nil) {
		return 0 // can't tell: let it through; the fallback still counts failures
	}
	return n
}

func (l *RedisLimit) untilNextWindow() time.Duration {
	w := int64(l.window.Seconds())
	return time.Duration(w-time.Now().Unix()%w) * time.Second
}
```

1. **`TxPipelined`** sends `INCR` and `EXPIRE` together, in one round trip, as one transaction (`MULTI`/`EXEC`), so no other command can land between them.
2. **`ExpireNX`** sets the expiry only if the key doesn't have one yet (Redis 7), so the window ends at the same time however many requests come in. The slot number in the key (the minute since 1970, for a one-minute window) means each window is its own key.
3. **If Redis can't be reached, it falls back to [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]]' in-memory buckets.** Failing open completely would switch off the login limit exactly when someone has knocked Redis over; failing closed would lock every customer out. The local limit is the middle way: per server, but still a limit.
4. **`Used`** looks without counting, for the login limit, which only counts failures. The login handler becomes: if `Used` is already at the limit, 429; otherwise try the login, and on `ErrWrongLogin`, `Take`.

A fixed window is simpler than [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]]' token bucket, with one known weakness: a caller can send the whole limit at 12:00:59 and again at 12:01:00, twice the limit in two seconds. For a general limit and a login limit, that's fine. If you ever need the smoother behaviour shared across servers, `github.com/go-redis/redis_rate` does a token-bucket-style limit in Redis, from the go-redis team.

`run` builds the queue Redis's client once (`redis.ParseURL(getenv("REDIS_URL"))`) and passes it in, like every other dependency. `apptest` keeps [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]]' in-memory `Limiters`.

## Step 7: what the cache must never hold
<!-- bite: 3f5eff24-5bc6-4a22-b67a-afe15f54b8fd -->

Before testing, one list worth keeping on the wall:

1. **Anything personal in a shared key.** Orders, payments, profiles. If it belongs to one person, it doesn't go in a cache everyone reads.
2. **Anything a decision rests on.** Stock levels for placing an order, a user's role for a permission check, a payment's status for "may the kitchen cook this". Decide from the database.
3. **Secrets.** Tokens, keys, password hashes. A cache is a copy, and copies leak.
4. **Whole responses with a view in them.** Cache the data; present per request.

## Step 8: testing the cache
<!-- bite: 79e4b9eb-d85f-4c2d-9768-5f60d142df16 -->

1. **An in-memory `Store`** for the fast tests: a map behind a mutex, with the three methods. (`Incr` parses the stored value with `strconv.ParseInt`, adds one, and stores it back.) `apptest.New` uses it. Most HTTP tests should behave the same with or without a cache, which is itself a good test.
2. **The invalidation test**, the one that matters most:

```go
func TestNewPriceShowsStraightAway(t *testing.T) {
	a := apptest.New(t)
	staff := a.Login(t, auth.RoleStaff)
	type dish struct {
		Data struct {
			Price struct{ Amount int64 } `json:"price"`
		} `json:"data"`
	}

	before := apptest.Decode[dish](t, a.Do(t, "GET", "/v2/menu/1", nil))
	a.Do(t, "PATCH", "/v2/menu/1", map[string]any{"price": map[string]any{"amount": 200000, "currency": "NGN"}},
		apptest.Token(staff))
	after := apptest.Decode[dish](t, a.Do(t, "GET", "/v2/menu/1", nil))

	if before.Data.Price.Amount == 200000 || after.Data.Price.Amount != 200000 {
		t.Errorf("price before %d, after %d; want it to change to 200000",
			before.Data.Price.Amount, after.Data.Price.Amount)
	}
}
```

3. **The "Redis is down" test**: build the cache with a `Store` whose every method returns an error, and check `GET /v2/menu` still answers 200. That's the fail-open promise, checked.
4. **The stampede test**: a load function that counts its calls and sleeps 50 ms; call `GetOrLoad` from 20 goroutines at once with the same key; check the load ran **once**. Then cancel one caller's context half-way, and check the other 19 still get the value.
5. **The ETag test**: a `GET`, then the same `GET` with its `ETag` in `If-None-Match`: 304, no body. Then change the dish, and the same `If-None-Match` gets 200 with the new body.

## The Go in this lesson
<!-- bite: 193e828e-40c1-43a0-a670-6d2dfd97b183 -->

1. **`redis.ParseURL(url)`** and the options struct: go-redis reads a `redis://` URL into `*redis.Options`, whose fields you can change before `NewClient`.
2. **`rdb.TxPipelined(ctx, func(p redis.Pipeliner) error {...})`**: Queues several commands and sends them together, as one `MULTI`/`EXEC` transaction. The command values (`count`) are filled in when it returns.
3. **`sum[:12]`**: A slice of the first 12 bytes of a 32-byte array. Enough of a SHA-256 to be unique for cache keys and ETags, and shorter to read.
4. **`time.Now().Unix() / int64(window.Seconds())`**: Integer division throws away the remainder, so every second inside one window gives the same slot number.
5. **`h.Add("Vary", ...)`**: [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|Security 1]] again: `Add`, because CORS may already have set a `Vary`.

## Your project so far
<!-- bite: c08ca910-3577-4833-b063-cb183cbd5860 -->

```text
mama-put/
├── .env                           ← CACHE_REDIS_URL (a second Redis, allkeys-lru)
├── go.mod                         ← redis/go-redis/v9, x/sync
├── cmd/
│   ├── api/main.go                ← cache Redis, cache.New, queue Redis client for rate limits
│   └── worker/main.go             ← builds the cache too, so processed photos bump the menu
└── internal/
    ├── cache/                     ← NEW package
    │   ├── cache.go               ← Store, ErrMiss, GetOrLoad[T] (singleflight, jitter, fail open), Generation, Bump
    │   ├── redis.go               ← the Redis Store: 200 ms timeouts, one retry
    │   └── memory.go              ← NEW: the in-memory Store for tests
    ├── httpx/
    │   ├── json.go                ← WriteCacheable: ETag, 304, Cache-Control, Vary
    │   ├── nostore.go             ← NEW: Cache-Control: no-store for personal routes
    │   └── redislimit.go          ← NEW: fixed-window limits in Redis, in-memory fallback
    ├── menu/
    │   ├── service.go             ← List and Get through the cache; every write bumps "menu"
    │   └── handlers.go            ← WriteCacheable, cacheControlFor
    ├── auth/
    │   └── handlers.go            ← login limit uses RedisLimit (Used, then Take on failure)
    └── apptest/
        └── apptest.go             ← the memory cache store
```

## Common mistakes
<!-- bite: c6bb92bf-1926-4b56-88b1-4d6d8ba49610 -->

1. **Deciding from a cached value.** Stock, roles, payment status: decide from the database.
2. **Caching whole responses that depend on who's asking.** Cache data; present per request.
3. **One Redis for the queue and the cache.** One eviction policy can't suit both. Two.
4. **No TTL "because we invalidate".** The day a bump fails, the copy lives for ever.
5. **Bumping before writing.** A request in between caches the old data under the new generation.
6. **`KEYS pattern` to find what to invalidate.** It blocks Redis. Use generations.
7. **A cache that fails closed.** If the menu breaks when Redis does, the cache has made you less reliable. Fail open, with short timeouts.
8. **Using the first caller's context inside `singleflight`.** One cancelled request cancels everyone's load. `context.WithoutCancel`.
9. **Cache keys from unchecked input.** Attackers fill your cache with junk. Key on validated queries only.
10. **No `Vary` when the body depends on a header.** A shared cache hands one person's answer to another.
11. **Personal answers without `no-store`.** They stay on shared computers' disks.
12. **Rate-limit counters in the cache Redis.** Eviction resets attackers' counts. Keep them in the `noeviction` one.

## Check your understanding
<!-- bite: f5d36132-4d6e-40a8-a8cd-38a0285df472 -->

Try each one before you open the answer.

1. <!-- q: open id="7832ee9f-e733-4d5d-9263-ad9f8e8a6af5" -->
   Mama changes the price of jollof. Which cached lists are cleared, and how, without knowing their keys?

   <details><summary>Answer</summary>

   All of them. The write goes to Postgres first, then `Bump(ctx, "menu")` increments the generation with one `INCR`. Every new request builds keys with the new number, so they miss and load fresh data; the old keys are never read again and expire within the TTL. No key search, no `KEYS menu:*` blocking Redis for everyone.

   </details>

2. <!-- q: open id="44b3692b-c371-4707-98e4-ba08a7eb0bf4" -->
   What if the bump runs *before* the database write — or fails outright after it?

   <details><summary>Answer</summary>

   Before: a request in between loads the *old* price under the *new* generation and keeps it for the TTL — the bump is spent and the wrong answer looks fresh. After a failed bump: the old generation survives, but every copy still carries its 10-second TTL, so stale data lives at most 10 seconds. Write first, then bump; always set a TTL, even on things you invalidate by hand.

   </details>

3. <!-- q: open id="1f0b03bf-c3ea-4ead-a0c1-161f7cc4f7e1" -->
   The cache Redis is switched off. What happens to `GET /v2/menu`, and to a price change?

   <details><summary>Answer</summary>

   Reads fail quickly (200 ms at most), are logged, and fall through to Postgres, so the menu still works — just with no caching. A price change still saves; the bump fails and is logged, but since nothing could be read from the cache anyway, nobody sees stale data. When the cache comes back, any old copies left in it expire within their TTL.

   </details>

4. <!-- q: open id="df2254d4-1ead-44ab-8b3a-194fb17c8118" -->
   Why do rate-limit counts go in the queue's Redis, not the cache's?

   <details><summary>Answer</summary>

   Because the cache Redis evicts keys when it's full — and an evicted counter is a reset limit: an attacker's failed logins would be forgotten exactly when the cache is busiest. The queue's Redis never evicts, and the counters expire on their own. Things you can't lose stay apart from things you can.

   </details>

5. <!-- q: open id="883ea96b-c05f-4708-b269-5a3bb00cd694" -->
   A phone repeats `GET /v2/menu` with `If-None-Match` carrying the last `ETag`, and nothing changed. What does it get, and what two headers make sure a shared proxy can't hand that answer to the wrong caller?

   <details><summary>Answer</summary>

   `304 Not Modified` with no body — the phone keeps its copy, saving the transfer, and `cacheControlFor` said `public` only where the body depends on nothing personal. On any route where the body varies by caller or origin, `Vary` (written with `Add`, since CORS may have set one) tells shared caches "this answer is only valid for requests that looked like this one".

   </details>

## Practice
<!-- bite: a84e8380-9b46-4944-b3d5-d5e1a322ecf1 -->

1. Write `cache.Memory`, the in-memory `Store`, with TTLs that really expire (store the expiry time and check it in `Get`), and use it in `apptest`.
2. Write the stampede test and the cancelled-caller test from step 8.
3. Add `httpx.NoStore`, apply it to the orders, payments and auth routes, and check with `curl -sI` that `/v2/orders/1` says `no-store` and `/v2/menu` doesn't.
4. Add negative caching for missing dishes: when `Find` returns `ErrDishNotFound`, store a small marker for 5 seconds, and return the same error from the marker. Make sure adding a dish with that ID (it can't happen with identity columns, but pretend) would be cleared by the generation bump.
5. Count hits and misses: give `Cache` two `atomic.Int64` counters and log their totals once a minute. [[backend/frameworks/net-http/08-production/076-observability-2|Observability 2]] turns them into metrics.

**Done when** a repeat of `GET /v2/menu` within 10 seconds doesn't reach Postgres (watch the request log, or count queries); a price change shows on the very next request; stopping the cache Redis leaves the menu working; a repeat with `If-None-Match` gets 304; the login limit holds across two copies of the API running on different ports; and `make test` passes.

## Before moving on
<!-- bite: 6656abd7-46b4-4f81-9108-15b719641887 -->

Mama Put API now remembers answers it's already worked out. The menu comes from a cache that fails open, turns stampedes into one query, is cleared in one step by a generation bump, and never mixes up who sees what. Phones get ETags and 304s, personal answers are never stored, and rate limits finally hold across every server.

There's one screen this doesn't help: the kitchen's. Right now it asks `GET /v2/orders?status=pending` every few seconds, to see if anything new has arrived. Most of those requests get the same answer as last time; and an order that arrives just after a refresh waits until the next one. The kitchen wants new orders to *appear*, the moment they're paid. That's real-time updates, the next lesson.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/048-real-time-1|Real-time Updates 1: A Stream for the Kitchen]]. Server-sent events over plain HTTP, one writing goroutine, and snapshots that make loss impossible.

## Related
<!-- bite: 9a1b9e2d-52a9-470d-92bd-8d336981948d -->

- [[backend/frameworks/net-http/05-what-real-products-need/044-caching-1|Previous: Caching with Redis 1: Cache-Aside, at the Right Layer]]
- [[backend/frameworks/net-http/05-what-real-products-need/048-real-time-1|Next: Real-time Updates 1: A Stream for the Kitchen]]
- [[backend/frameworks/express/05-what-real-products-need/044-caching-2|The same lesson in Express]] — ioredis, an in-flight map, and Express's own ETags
- [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — the guarded `UPDATE` that makes stale counts safe

## About this lesson
<!-- bite: 6eb58d66-8b0d-4b4e-ac90-b77ca230f326 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Advanced. Lesson 45, part 2 of 2 on caching, in [[backend/frameworks/net-http/index|net/http]]. Covers invalidation by generation (write first, then bump; TTL as backstop), hand-written HTTP caching with `ETag`, `Cache-Control` and `Vary`, fixed-window rate limits shared in the queue's Redis with an in-memory fallback, what the cache must never hold, and testing the cache fail-open and stampede-free. Written for Go 1.24 or later, go-redis v9 and Redis 7.
- **History:** split from the old lesson *Caching with Redis* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's helper items live in [[backend/frameworks/net-http/05-what-real-products-need/044-caching-1|Caching with Redis 1]] now, and the stampede and wrong-view questions moved there with them.
