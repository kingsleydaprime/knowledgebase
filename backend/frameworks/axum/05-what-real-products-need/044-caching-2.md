---
id: dc785c71-0bd1-4b6e-b8dd-0904c3c997be
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

**This lesson carries on from [[backend/frameworks/axum/05-what-real-products-need/043-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]].**

## Step 4: keeping it honest, with generations
<!-- bite: 2041752e-36ad-434d-a6d9-23c83cb26be4 -->

Now the hard part, the one in the famous joke ("there are only two hard things in computer science: cache invalidation and naming things").

When Mama changes the price of jollof, which keys must go? `menu:...:dish:1`, obviously. But also *every* list that contains jollof: page 1, page 1 sorted by price, the search for "rice", the filter for "under ₦2,000"... We don't know which of those exist, and searching Redis for them (`KEYS menu:*`) is slow and blocks Redis while it runs.

So we don't find them. We make them unreachable. Every menu key has a **generation number** in it: `menu:7:list:...`. When anything on the menu changes, `bump("menu")` adds one with Redis's `INCR`. Now every request builds keys starting `menu:8:`, which don't exist yet, so they miss and load fresh data. The old `menu:7:` keys are never read again, and their TTLs clear them away.

One `INCR`, and the whole menu cache is new. It costs one extra tiny Redis read per request (the generation), and that's worth it.

Every write in `MenuService` ends with a bump:

```rust
    pub async fn add(&self, mut new: NewDish) -> Result<Dish, MenuError> {
        new.name = new.name.trim().to_string();
        if new.name.is_empty() {
            return Err(MenuError::NoName);
        }
        if new.price <= Kobo(0) {
            return Err(MenuError::BadPrice);
        }
        let dish = self.store.add(new).await?;
        self.cache.bump("menu").await; // after the write: never before
        Ok(dish)
    }
```

and `change`, `set_photo`, `set_processed_photo` (only when it changed something) and `remove` the same.

The order matters: **write to the database first, then bump.** Bump first, and a request in between could load the *old* data under the *new* generation, and keep it for 10 seconds.

And what if the bump fails, because the cache Redis is down at that moment? The old copies stay until their TTL runs out: at most 10 seconds of stale menu. That's why there's a TTL at all, even though edits clear the cache: it's the backstop that limits how wrong the cache can ever be. **Always set a TTL**, even on things you clear by hand.

Placing an order changes `portionsLeft` but doesn't bump. That's the choice from step 1: at lunch, bumping on every order would empty the cache every few seconds, and the cache would do nothing. Ten seconds of slightly old portion counts is the price, and the guarded `UPDATE` makes it safe to pay.

Against real Redis:

```bash
for i in 1 2 3; do curl -s -o /dev/null -w "menu read $i: %{time_total}s\n" localhost:8080/v2/menu; done
redis-cli -p 6380 --scan
```

```text
menu read 1: 0.032329s
menu read 2: 0.002606s
menu read 3: 0.002591s
menu:0:list:e5990e91b1ee821f1e6f539a
```

32 ms for the first, from Postgres; under 3 ms after, from the copy. Edit a dish, and `redis-cli -p 6380 get gen:menu` says `1`: every key now starts `menu:1:`.

## Step 5: HTTP caching, so phones don't even ask
<!-- bite: 91be490d-4c6c-46a6-8a24-39924241b3de -->

Redis saves Postgres the work. HTTP caching can save the *download*.

**`ETag` and 304.** An `ETag` is a short fingerprint of a response's body. When the phone asks again, it sends `If-None-Match: <that fingerprint>`. If the new body has the same fingerprint, we answer **304 Not Modified** with no body, and the phone uses the copy it has. On a slow mobile connection, 200 bytes of headers instead of the whole menu is a real difference.

Axum doesn't add ETags to the JSON you send; that's for you to choose. (tower-http's `ServeDir`, which serves lesson 14's photos, already does for files.) `src/http/caching.rs`:

```rust
//! HTTP caching: an `ETag` so a phone that already has the answer gets a tiny 304, and `Cache-Control`
//! saying who may keep a copy, and for how long.

use axum::{
    body::Body,
    http::{HeaderMap, HeaderValue, StatusCode, header},
    response::{IntoResponse, Response},
};
use base64::{Engine, engine::general_purpose::URL_SAFE_NO_PAD};
use serde::Serialize;
use sha2::{Digest, Sha256};
use tower_http::set_header::SetResponseHeaderLayer;

/// For the menu: the same for everyone, so any cache (the phone, a CDN) may keep it for 10 seconds.
pub const PUBLIC_10S: HeaderValue = HeaderValue::from_static("public, max-age=10");

/// `body` as JSON, with an `ETag`. If the request's `If-None-Match` already names that `ETag`,
/// the answer is 304 with no body: the client uses the copy it has.
pub fn cacheable(request: &HeaderMap, body: &impl Serialize, cache_control: HeaderValue) -> Response {
    let bytes = serde_json::to_vec(body).expect("a response body is always JSON");
    let hash = Sha256::digest(&bytes);
    let etag = format!("\"{}\"", URL_SAFE_NO_PAD.encode(&hash[..12]));

    let has_it = request
        .get(header::IF_NONE_MATCH)
        .and_then(|v| v.to_str().ok())
        .is_some_and(|tags| tags.split(',').any(|tag| tag.trim() == etag || tag.trim() == "*"));
    let mut response = if has_it {
        StatusCode::NOT_MODIFIED.into_response()
    } else {
        ([(header::CONTENT_TYPE, "application/json")], Body::from(bytes)).into_response()
    };
    let headers = response.headers_mut();
    headers.insert(header::ETAG, HeaderValue::from_str(&etag).expect("base64 is a valid header"));
    headers.insert(header::CACHE_CONTROL, cache_control);
    response
}

/// For anything personal (orders, payments, accounts): no copy anywhere, not even on the phone's disk.
pub fn no_store() -> SetResponseHeaderLayer<HeaderValue> {
    SetResponseHeaderLayer::if_not_present(header::CACHE_CONTROL, HeaderValue::from_static("no-store"))
}
```

1. **The fingerprint is a hash of the body's bytes**, so the same answer always has the same `ETag`, on any server, after any restart.
2. **A 304 still carries `ETag` and `Cache-Control`**, as the HTTP rules require, but no body.
3. **`Cache-Control: public, max-age=10`** tells the phone, and any shared cache between us (a CDN, lesson 38), that it may reuse this answer for 10 seconds without asking at all. The menu is the same for everyone, so `public` is right.
4. **`no-store` for anything personal.** Orders, payments and accounts must never be kept, not even on the phone's disk: a shared computer at a cyber café shouldn't keep Ada's order history. It's a Tower layer from tower-http, `if_not_present` so a route can still choose otherwise.

This saves the download, not our work: we still build the body to fingerprint it. Redis is what saves our work. Together, a lunchtime menu refresh is one Redis read, a hash, and 200 bytes on the wire.

The menu's `list` and `get_one` handlers take the request's headers, and answer with `cacheable` instead of `Data`:

```rust
async fn get_one<V: MenuVersion>(
    State(menu): State<MenuService>,
    headers: HeaderMap,
    Path(id): Path<i64>,
) -> Result<Response, ApiError> {
    let dish: V::Dish = menu.get(id).await?.into();
    Ok(cacheable(&headers, &Envelope { data: dish }, PUBLIC_10S))
}
```

`Envelope` is lesson 7's `{"data": ...}` shape, its field now `pub` so it can be built here. And in `src/lib.rs`, the personal routers get `no_store`:

```rust
        .merge(orders::router::<_, version::V2>().route_layer(idempotent.clone()).layer(http::no_store()))
        .merge(payments::router().route_layer(idempotent).layer(http::no_store()))
        .merge(auth::router(state.login_limiter.clone()).layer(http::no_store()))
```

(v1's orders router too.) A `layer` on a router wraps only that router's routes, so the menu keeps its own `Cache-Control`.

```bash
curl -si localhost:8080/v2/menu | grep -iE '^(HTTP|etag|cache-control)'
curl -si localhost:8080/v2/menu -H 'If-None-Match: "1BWjKLor-HeUZfio"' | grep -iE '^(HTTP|etag)'
```

```text
HTTP/1.1 200 OK
etag: "1BWjKLor-HeUZfio"
cache-control: public, max-age=10
HTTP/1.1 304 Not Modified
etag: "1BWjKLor-HeUZfio"
```

Change a dish, and the same `If-None-Match` gets a 200 with the new menu: a new body is a new fingerprint.

## Step 6: rate limits, shared at last
<!-- bite: 21f77d56-dfd8-42a1-92bc-17b2d01e8bd7 -->

Now that Redis is running, the login counts can live there, so every copy of the app sees the same numbers. In the limits Redis, of course, never the cache one.

The simplest shared limit is a **fixed window**: count requests per address per minute, in a key that expires soon after its minute ends. `src/http/shared_limit.rs`:

```rust
//! A rate limit every copy of the app shares, counted in Redis. If Redis can't be reached,
//! each copy falls back to its own in-memory limit (lesson 14's), so there's always a limit.

use std::{
    net::IpAddr,
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};

use axum::{
    extract::{Request, State},
    http::{HeaderValue, StatusCode, header},
    middleware::Next,
    response::{IntoResponse, Response},
};
use redis::aio::ConnectionManager;

use super::{ApiError, ClientIp, RateLimiter};

/// `limit` requests per `window` for each client address, counted in Redis.
#[derive(Clone)]
pub struct SharedLimit {
    /// `None`: no Redis at all (in tests), so only the fallback counts.
    redis: Option<ConnectionManager>,
    name: &'static str,
    limit: i64,
    window: Duration,
    fallback: RateLimiter,
}

impl SharedLimit {
    pub fn new(redis: ConnectionManager, name: &'static str, limit: i64, window: Duration, fallback: RateLimiter) -> Self {
        SharedLimit { redis: Some(redis), name, limit, window, fallback }
    }

    /// Only this program's own memory: for tests, and for running without Redis.
    pub fn local(fallback: RateLimiter) -> Self {
        SharedLimit { redis: None, name: "local", limit: 0, window: Duration::from_secs(60), fallback }
    }

    /// Counts one request from `ip`. `Err` says how long to wait.
    pub async fn take(&self, ip: IpAddr) -> Result<(), Duration> {
        let Some(redis) = &self.redis else {
            return self.fallback.check(ip, Instant::now());
        };
        let now = SystemTime::now().duration_since(UNIX_EPOCH).expect("after 1970").as_secs();
        let window = self.window.as_secs();
        // One key per address per window: `rl:login:203.0.113.7:29591365`. A new window is a new key.
        let key = format!("rl:{}:{ip}:{}", self.name, now / window);
        let counted: redis::RedisResult<(i64,)> = redis::pipe()
            .atomic() // MULTI ... EXEC: nothing can land between the two
            .incr(&key, 1)
            .expire(&key, window as i64) // gone soon after its window ends
            .ignore()
            .query_async(&mut redis.clone())
            .await;
        match counted {
            Ok((count,)) if count > self.limit => Err(Duration::from_secs(window - now % window)),
            Ok(_) => Ok(()),
            Err(e) => {
                tracing::warn!(cause = %e, "shared rate limit unreachable; using this server's own");
                self.fallback.check(ip, Instant::now())
            }
        }
    }
}
```

1. **One key per address per window.** `now / window` is the number of the current minute since 1970, so `rl:login:203.0.113.7:29923000` is this address's count for this minute, and the next minute is a new key starting from nothing. The `EXPIRE` only clears old keys away.
2. **`redis::pipe().atomic()`** sends `INCR` and `EXPIRE` together, in one round trip, as one Redis transaction (`MULTI` ... `EXEC`), so no other command can land between them. `.ignore()` drops `EXPIRE`'s answer, so the result is just the count, as a one-item tuple.
3. **If Redis can't be reached, it falls back to lesson 14's in-memory buckets.** Failing open completely would switch off the login limit exactly when someone has knocked Redis over; failing closed would lock every customer out. The local limit is the middle way: per server, but still a limit.
4. **`SharedLimit::local`** has no Redis at all. `TestApp` uses it, so tests keep lesson 14's limit and need no Redis.

The middleware is lesson 14's, calling `take` instead of `check`. `auth::router` takes a `SharedLimit`, `AppState.login_limiter` is one, and `main` builds it:

```rust
    // Ten tries a minute from one address, counted across every copy of the app: plenty for a person,
    // useless for a guessing program. If that Redis is down, each copy keeps lesson 14's own limit.
    let fallback = RateLimiter::new(10, Duration::from_secs(6), http.behind_proxy);
    let limits = cache::connect_lazily(&env("LIMITS_REDIS_URL")?)?;
    let login_limiter = SharedLimit::new(limits, "login", 10, Duration::from_secs(60), fallback);
    let staff_key = StaffKey::from_env()?;
```

A fixed window has one known weakness: a caller can use all ten tries at 12:00:59 and ten more at 12:01:00, twenty in two seconds. For a login limit, that's fine: it still stops a guessing program from making thousands of tries.

```bash
for i in $(seq 1 11); do
  curl -s -o /dev/null -w "%{http_code} " localhost:8080/v2/auth/login \
    -H 'content-type: application/json' -d '{"email":"nobody@example.com","password":"guess-guess-guess"}'
done
redis-cli -p 6381 --scan
```

```text
401 401 401 401 401 401 401 401 401 401 429
rl:login:127.0.0.1:29923000
```

Ten wrong guesses, then 429 with `retry-after: 12`, the seconds left in this minute. The key's value is `11`, and its TTL `60`.

## Step 7: the cache going down, for real
<!-- bite: 6f8e390e-bc00-4bfe-9f58-55a66c417d06 -->

Stop the cache Redis while the app runs:

```bash
redis-cli -p 6380 shutdown nosave
curl -s -o /dev/null -w "menu with the cache down: %{http_code} in %{time_total}s\n" localhost:8080/v2/menu
```

```text
menu with the cache down: 200 in 0.071403s
```

and the log says why it was slower:

```text
WARN request{method=GET path="/v2/menu" ...}: mama_put::cache: cache read failed, using the database key="menu:0:list:e5990e91b1ee821f1e6f539a" cause=cache: Connection refused (os error 111)
```

Start it again, and the next read is back to 3 ms, with no restart of the app: the `ConnectionManager` remade its connection by itself.

## Step 8: what the cache must never hold
<!-- bite: 07e67a15-a907-4ba9-ad2b-baff3dc75922 -->

Before testing, one list worth keeping on the wall:

1. **Anything personal in a shared key.** Orders, payments, profiles. If it belongs to one person, it doesn't go in a cache everyone reads.
2. **Anything a decision rests on.** Plates left when placing an order, a user's role for a permission check, a payment's status for "may the kitchen cook this". Decide from the database.
3. **Secrets.** Tokens, keys, password hashes. A cache is a copy, and copies leak.
4. **Whole responses with a version or a view in them.** Cache the data; shape it per request.

## Step 9: testing the cache
<!-- bite: d46e5058-312c-4dfe-b7d8-88163469b3e4 -->

`Settings` in `tests/common/mod.rs` gains `cache: Cache`, `Cache::in_memory()` unless a test says otherwise, and `TestApp` keeps it as `app.cache`. Most whole-app tests behave the same with or without a cache, which is itself a good test: all 60 from before still pass. `tests/caching.rs` adds five.

**The one that matters most**, that an edit shows at once, and that orders still decide from Postgres:

```rust
#[sqlx::test]
async fn a_new_price_shows_straight_away(pool: PgPool) {
    let app = TestApp::new(pool).await;
    let dish = app.dish("Jollof rice", 1500, 40).await;
    let price = || async { app.get(&format!("/v2/menu/{dish}")).send().await.body["data"]["price"]["amount"].clone() };

    assert_eq!(price().await, 150000);
    assert_eq!(price().await, 150000, "the second read comes from the cache");
    let change = app.patch(&format!("/v1/menu/{dish}")).header("x-staff-key", STAFF_KEY).json(json!({"priceNaira": 2000})).send().await;
    assert_eq!(change.status, StatusCode::OK);
    assert_eq!(price().await, 200000, "the edit cleared every copy");

    // Orders don't clear it: the cache may show an old count, but the order is decided by Postgres.
    sqlx::query!("UPDATE dishes SET portions_left = 0 WHERE id = $1", dish).execute(&app.pool).await.unwrap();
    assert_eq!(app.get(&format!("/v2/menu/{dish}")).send().await.body["data"]["portionsLeft"], 40, "an old count, for up to 10 s");
    let ada = app.user("ada@example.com", "customer").await;
    let order = app.post("/v2/orders").bearer(&ada).json(json!({"dishId": dish, "quantity": 1})).send().await;
    order.assert_problem(StatusCode::UNPROCESSABLE_ENTITY, "not-enough-portions");
}
```

**A broken cache**, a `CacheStore` whose every method fails: the menu still answers 200, and an edit still succeeds although its bump fails.

**The stampede**, with no database at all, just a slow pretend load that counts its calls:

```rust
#[tokio::test]
async fn a_stampede_is_one_load() {
    let cache = Cache::in_memory();
    let loads = Arc::new(AtomicUsize::new(0));
    let load = || async {
        loads.fetch_add(1, Ordering::SeqCst);
        tokio::time::sleep(Duration::from_millis(50)).await; // a slow query, at lunchtime
        Ok::<_, CacheError>("the menu".to_string())
    };

    let answers = join_all((0..20).map(|_| cache.get_or_load("menu:0:list:x", Duration::from_secs(10), load))).await;
    assert!(answers.iter().all(|a| a.as_deref().ok() == Some("the menu")));
    assert_eq!(loads.load(Ordering::SeqCst), 1, "twenty requests, one query");

    // The one loading gives up half-way (its request is dropped). The next in line loads instead.
    let first = cache.get_or_load("menu:0:list:y", Duration::from_secs(10), load);
    let gave_up = tokio::time::timeout(Duration::from_millis(10), first).await;
    assert!(gave_up.is_err());
    let next = cache.get_or_load("menu:0:list:y", Duration::from_secs(10), load).await;
    assert_eq!(next.as_deref().ok(), Some("the menu"), "someone else's give-up isn't our error");
}
```

`tokio::time::timeout` gives up on the first load after 10 ms, and dropping it is exactly what a closed app does to a request. The next caller still gets the menu.

**The ETag**: a `GET`, the same `GET` with its `ETag` in `If-None-Match` gets 304 with no body, and after an edit the same `If-None-Match` gets 200. And **nothing personal is kept**: `/v2/orders` and `/v2/auth/me` say `no-store`.

**A mutation check.** Take the `bump` out of `change` and run the tests. Two fail:

```text
test a_new_price_shows_straight_away ... FAILED
test a_phone_that_has_the_menu_gets_a_304 ... FAILED
assertion `left == right` failed: the edit cleared every copy
  left: Number(150000)
 right: 200000
```

Put it back.

```bash
cargo test
```

65 tests, all passing. (The Redis code itself isn't run by the tests: `MemoryStore` and `SharedLimit::local` stand in. Steps 4 to 7 are where it was checked against real Redis.)

## The Rust in this lesson
<!-- bite: 7652b013-9dd8-4363-86ec-2ac3a8ec819f -->

1. **A generic method on a type that isn't generic**, `fn get_or_load<T, E, F, Fut>(&self, ...)`: Rust lets a method bring type parameters of its own.
2. **`F: FnOnce() -> Fut, Fut: Future<Output = Result<T, E>>`**, and calling it with **`|| async { ... }`**: A closure that, when called, gives back a future. It's how you pass "some async work, to run later" to a function.
3. **`std::sync::Mutex` and `tokio::sync::Mutex`, side by side**: The first for things held for a moment, never across `.await`; the second for things held *across* `.await`.
4. **A `MutexGuard` dropped by cancelling**: When a future is dropped, everything it owns is dropped, locks included. That's why a cancelled load can't block the line.
5. **`Arc::strong_count`**: How many `Arc`s point at the same value right now.
6. **`entry(key).or_default()`**: Gets a map's value for a key, putting in a fresh default one first if there isn't one.
7. **`#[serde(transparent)]`**: A wrapper type that turns into JSON as just its inner value: `Kobo(150000)` is `150000`.
8. **`format!("{filter:?}")`**: The `Debug` text of a value, with every field: here, the source of a cache key.
9. **`AsyncCommands`**: The redis crate's trait that gives a connection methods like `get`, `pset_ex` and `incr`. Their answer type is chosen by what you ask for, `Option<Vec<u8>>` or `i64`.
10. **`redis::pipe().atomic()...query_async::<(i64,)>`**: Several commands in one round trip, in one Redis transaction. The answer's type is a tuple, one item per command not `.ignore()`d.
11. **`const` values**, `pub const PUBLIC_10S: HeaderValue = HeaderValue::from_static(...)`: Made when the program is compiled, so using one costs nothing.
12. **`Option::is_none_or`**: True for `None`, or for `Some` whose value passes the test.
13. **A module named after a crate**: Inside `cache`, a module called `redis` would hide the `redis` crate, so it's `redis_store`.

## Your project so far
<!-- bite: b6fbfc9e-b6a4-431f-957e-2c44151c2cc0 -->

```text
mama-put/
├── .env                          ← CACHE_REDIS_URL, LIMITS_REDIS_URL
├── Cargo.toml                    ← redis (tokio-comp, connection-manager)
├── src/
│   ├── main.rs                   ← a Cache on the cache Redis; SharedLimit on the limits Redis
│   ├── bin/worker.rs             ← the same Cache, so processed photos clear the API's copies
│   ├── lib.rs                    ← no_store on orders, payments and auth
│   ├── cache/                    ← NEW
│   │   ├── mod.rs                ← CacheStore, Cache: get_or_load (lines per key), generation, bump, jitter
│   │   ├── redis_store.rs        ← RedisStore; connect_lazily with 200 ms timeouts and no retries
│   │   └── memory.rs             ← MemoryStore, for tests
│   ├── http/
│   │   ├── caching.rs            ← NEW: cacheable (ETag, 304, Cache-Control), no_store
│   │   ├── shared_limit.rs       ← NEW: SharedLimit (fixed window in Redis, falls back to RateLimiter)
│   │   └── error.rs              ← Envelope.data is pub
│   ├── menu/
│   │   ├── service.rs            ← list and get through the cache; every write bumps "menu"
│   │   ├── handlers.rs           ← list and get_one answer with cacheable
│   │   └── model.rs              ← Dish: Serialize, Deserialize (for the cache only)
│   ├── auth/handlers.rs          ← the login routes use SharedLimit
│   └── money.rs                  ← Kobo: Serialize, Deserialize, transparent
└── tests/
    ├── common/mod.rs             ← Settings.cache; SharedLimit::local
    └── caching.rs                ← NEW: 5 tests
```

## Common mistakes
<!-- bite: f3d5a0de-3a58-4c78-b781-d548a74fb8af -->

1. **Caching what a decision rests on.** Show from the cache; decide from the database.
2. **No TTL, because edits clear the cache.** One failed clear and the copy lives for ever. Always set a TTL.
3. **Bumping before writing.** A read in between keeps the old data under the new generation.
4. **Finding keys to delete with `KEYS`.** Slow, and it blocks Redis. Use generations.
5. **A cache error that fails the request.** The cache is a shortcut, not the truth. Log it and use the database.
6. **Long timeouts, or retries, on the cache.** A cache that takes a second is worse than no cache.
7. **One Redis for copies and counters.** Eviction throws away counters too. Keep what you can't lose apart.
8. **Caching whole responses.** Versions and field selection change the shape. Cache the data; shape it per request.
9. **Cache keys from unchecked input.** Check first, then hash.
10. **Personal responses without `no-store`.** Phones and shared computers keep them.

## Check your understanding
<!-- bite: d1b6027b-e9ad-4eb9-910f-1068addade04 -->

1. Why is it safe for the cached menu to show an old `portionsLeft`?
2. Redis is down. What happens to `GET /v2/menu`, and how long does it take?
3. 200 requests miss the same key at once. How many queries reach Postgres, and how?
4. The first request in line closes its app half-way through the load. What do the others see, and why is there nothing to fix in Rust?
5. How does one `INCR` make every cached list stale, without finding them?
6. Why must `add` write to Postgres *before* bumping the generation?
7. What does a phone get for `GET /v2/menu` with an `If-None-Match` that matches, and what does it save?
8. Why do the rate-limit counters live in a different Redis from the cache?

<details>
<summary>Answers, after your attempt</summary>

1. Because nothing is decided from it. An order takes plates with lesson 8's guarded `UPDATE` on the real row, so if the cache says 3 and there's 1, an order for 2 is refused correctly. The cache only shows.
2. It still answers 200. Every cache read fails within the 200 ms timeout, is logged and treated as a miss, and the request goes to Postgres. In practice it took about 70 ms.
3. One. Everyone who misses joins the key's line; the first loads and writes the copy, and the rest, when their turn comes, read the cache again and find it.
4. They see the menu. The dropped request's future is dropped, and its lock with it, so the next in line reads, misses and loads instead. In Rust, cancelling is dropping, and a lock is released on drop, so the cancel can't leave anyone stuck or pass its error on.
5. Every menu key has the generation inside it. `INCR` changes the generation, so every request now builds different keys, which miss and load fresh data. The old keys are never read again and expire by their TTL.
6. If it bumped first, a request between the bump and the write could load the old row and keep it under the new generation, for the whole TTL.
7. A 304 with no body, so it uses its own copy. It saves downloading the menu, though the server still builds the body to fingerprint it.
8. Because the cache must be allowed to evict when it's full, and counters must never be evicted: an evicted counter gives a guessing program fresh tries. One Redis server has one eviction policy.

</details>

## Practice
<!-- bite: fa6ffdc0-523a-437f-bce6-8625ca19f51b -->

1. Above `OrderService::get`, write one sentence saying why orders aren't cached, using step 1's table and step 8's list.
2. Add negative caching to `MenuService::get`: keep "no such dish" for 5 seconds. Write a test that a second request for a missing dish doesn't reach the store. (Hint: wrap a `MenuStore` that counts its calls.)
3. Write a test for `SharedLimit` against a real Redis, that runs only when `LIMITS_REDIS_URL` is set (`#[ignore]`, run with `cargo test -- --ignored`).
4. Add `Cache-Control: no-store` to `GET /v2/payments/{reference}` and check it in `nothing_personal_is_kept`. Is it already there? Why?
5. Count hits and misses: add two counters to `Cache`, and log them every minute from a task. Lesson 37 turns them into graphs.

**Done when** the second `GET /v2/menu` comes from Redis, an edit shows on the next read, a matching `If-None-Match` gets 304, eleven bad logins get a 429 counted in the limits Redis, stopping the cache Redis leaves the menu working, and `cargo test` runs 65 tests and passes.

## Before moving on
<!-- bite: 09bb0a6f-fbdb-48b4-bfe8-59c8cb96ded1 -->

The menu is fast now: one Redis read at lunchtime instead of a query, a 304 when the phone already has it, honest within a moment of every edit, and harmless when Redis is down. The login limit holds across every copy of the app.

But every answer is still something a phone has to *ask* for. The kitchen screen asks "any new orders?" every few seconds, all day, and nearly every answer is "no". It should be told the moment an order is paid, instead. That's real-time updates, the next lesson.

## Related
<!-- bite: f0ba6487-23e9-4539-abeb-cafc30c69273 -->

- [[backend/frameworks/axum/05-what-real-products-need/047-real-time-1|Next: Real-time Updates]]
- [[backend/frameworks/net-http/05-what-real-products-need/044-caching-1|The same lesson in net/http]] — `singleflight`, and the cancelled-load trap Rust doesn't have
- [[backend/frameworks/axum/04-who-can-do-what/029-security-1|Security]] — the rate limit this lesson shares
- [[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|Listing]] — the filters the cache keys are made from

## About this lesson
<!-- bite: f30ab8fa-ab27-4217-9540-96e51c0f5f68 -->

**Level:** Advanced. Lesson 19 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.88 or later (built and checked with 1.96), Axum 0.8, redis 1.8 and Redis 7. Covers deciding what to cache and how stale is acceptable, two Redis servers for copies and counters, a lazy `ConnectionManager` with short timeouts and no retries, a cache-aside helper that fails open, a per-key line of async mutexes against stampedes and why cancelling needs no special care in Rust, jitter, caching data rather than responses, generations for invalidation and why a TTL is still needed, `ETag`, 304, `Cache-Control` and `no-store`, a fixed-window rate limit in Redis with an in-memory fallback, what never to cache, and testing with an in-memory store, a broken store and a mutation check.

Split from the old lesson *Caching* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/axum/05-what-real-products-need/043-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]].
