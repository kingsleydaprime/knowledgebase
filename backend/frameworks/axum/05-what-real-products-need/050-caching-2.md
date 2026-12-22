---
id: dc785c71-0bd1-4b6e-b8dd-0904c3c997be
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

**Keeping a cache honest means making old copies unreachable the moment the real data changes — without hunting them down.**

## Before you start
<!-- bite: d842ff9a-7ad1-4f91-a6ff-9d9b82e4531f -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]], so the menu reads through `Cache::get_or_load`, both Redis servers are running, and `cargo test` passes.

After this lesson you will be able to:

1. Make a whole family of cached copies unreachable with one generation bump, and say why every copy still needs a TTL.
2. Answer a phone that already has the menu with a 304 instead of the whole body, and keep anything personal out of every cache with `no-store`.
3. Share the login limit across every copy of the app in Redis, falling back to each copy's own memory when Redis is down.
4. Test the cache through the whole app, including taking the bump away and watching the tests fail.

## What keeping a cache honest is
<!-- bite: 7f6ed46a-6e1b-486a-9bd6-5ef0026b97bc -->

[[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]] can fetch a copy in milliseconds — but when Mama changes the price of jollof, which of the hundred cached lists containing jollof must go? And why should a phone download the whole menu again when it already has the last one? You cannot list every key a dish appears in, and asking Redis to search for them (`KEYS menu:*`) is slow and blocks Redis while it runs. So instead of finding the copies, every key carries a generation number, and one bump makes every old key unreachable at once. The TTL is still there underneath: if the bump itself fails, no copy can be wrong for longer than its TTL.

This is part 2 of 2. Here: generations, HTTP caching, shared limits, what a cache must never hold, and testing.

## Where we stopped
<!-- bite: 253b13ee-a7c3-4fb4-8f05-6f9bd0c126ef -->

The menu service caches through `get_or_load`, stampedes join one line per key, and a dead Redis only makes reads slower. Two holes are left. Edits cannot clear the copies yet — `bump` exists but nothing calls it. And the login limit from [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]] is still per copy, in each server's memory.

## Terms used in this lesson
<!-- bite: ead4fe20-b7f5-4ab0-890b-7ae42825d3ea -->

1. **Generation**: This is a number inside every key of a family, like `menu:7:list:...`. Bumping it makes every old key unreachable, because new requests build keys with the new number.
2. **`ETag`**: This is a short fingerprint of a response's body, sent as a header. A client that already has a copy sends it back in `If-None-Match`, and if nothing changed, the answer is **304 Not Modified** with no body.
3. **`Cache-Control`**: This is a header saying who may keep a copy of this answer, and for how long: `public, max-age=10` for the menu, `no-store` for anything personal.
4. **Fixed window**: This is a rate limit counted per address per period — one key per minute, expiring when the minute does.

(Cache, hit and miss, TTL, cache-aside, invalidation, stampede and eviction are [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]]' terms.)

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

## Seeing a generation bump
<!-- bite: 011f5114-d490-415d-8d65-20e6168d5a09 -->

One edit, and the whole family is new:

![Every menu key carries the generation: menu:7:list:... and the other gen-7 lists serve reads until a dish is edited; the edit writes Postgres first, then one INCR makes gen:menu 8; every request now builds menu:8: keys, which miss and load fresh data, and the gen-7 copies are never read again and expire by their 10-second TTL; no KEYS search, and no key is found or deleted](../../../images/ax-cache-generation.svg)

## Step 5: HTTP caching, so phones don't even ask
<!-- bite: 91be490d-4c6c-46a6-8a24-39924241b3de -->

Redis saves Postgres the work. HTTP caching can save the *download*.

**`ETag` and 304.** An `ETag` is a short fingerprint of a response's body. When the phone asks again, it sends `If-None-Match: <that fingerprint>`. If the new body has the same fingerprint, we answer **304 Not Modified** with no body, and the phone uses the copy it has. On a slow mobile connection, 200 bytes of headers instead of the whole menu is a real difference.

Axum doesn't add ETags to the JSON you send; that's for you to choose. (tower-http's `ServeDir`, which serves [[backend/frameworks/axum/04-who-can-do-what/036-security-2|Security 2]]' photos, already does for files.) `src/http/caching.rs`:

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
3. **`Cache-Control: public, max-age=10`** tells the phone, and any shared cache between us (a CDN), that it may reuse this answer for 10 seconds without asking at all. The menu is the same for everyone, so `public` is right.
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

`Envelope` is [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]' `{"data": ...}` shape, its field now `pub` so it can be built here. And in `src/lib.rs`, the personal routers get `no_store`:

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

## Seeing a 304
<!-- bite: acff65e7-813f-4a1c-8358-2488bb118b96 -->

What the phone saves on a refresh where nothing changed:

![The phone sends If-None-Match with the ETag it holds; the server still builds the body and its hash, finds they match, and answers 304 Not Modified with the ETag and Cache-Control headers but no body, about 200 bytes instead of the whole menu; Redis saved the database work, the ETag saves the download; anything personal carries no-store instead, so no copy is kept anywhere](../../../images/ax-cache-etag.svg)

## Step 6: rate limits, shared at last
<!-- bite: 21f77d56-dfd8-42a1-92bc-17b2d01e8bd7 -->

Now that Redis is running, the login counts can live there, so every copy of the app sees the same numbers. In the limits Redis, of course, never the cache one.

The simplest shared limit is a **fixed window**: count requests per address per minute, in a key that expires soon after its minute ends. `src/http/shared_limit.rs`:

```rust
//! A rate limit every copy of the app shares, counted in Redis. If Redis can't be reached,
//! each copy falls back to its own in-memory limit (Security 1's), so there's always a limit.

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
3. **If Redis can't be reached, it falls back to [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]' in-memory buckets.** Failing open completely would switch off the login limit exactly when someone has knocked Redis over; failing closed would lock every customer out. The local limit is the middle way: per server, but still a limit.
4. **`SharedLimit::local`** has no Redis at all. `TestApp` uses it, so tests keep [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]' limit and need no Redis.

The middleware is [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]', calling `take` instead of `check`. `auth::router` takes a `SharedLimit`, `AppState.login_limiter` is one, and `main` builds it:

```rust
    // Ten tries a minute from one address, counted across every copy of the app: plenty for a person,
    // useless for a guessing program. If that Redis is down, each copy keeps Security 1's own limit.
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

`Settings` in `tests/common/mod.rs` gains `cache: Cache`, `Cache::in_memory()` unless a test says otherwise, and `TestApp` keeps it as `app.cache`. Most whole-app tests behave the same with or without a cache, which is itself a good test: the tests from before still pass. `tests/caching.rs` adds five.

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

All passing. (The Redis code itself isn't run by the tests: `MemoryStore` and `SharedLimit::local` stand in. Steps 4 to 7 are where it was checked against real Redis.)

## The Rust in this lesson
<!-- bite: 7652b013-9dd8-4363-86ec-2ac3a8ec819f -->

1. **`redis::pipe().atomic()...query_async::<(i64,)>`**: Several commands in one round trip, in one Redis transaction. The answer's type is a tuple, one item per command not `.ignore()`d.
2. **`const` values**, `pub const PUBLIC_10S: HeaderValue = HeaderValue::from_static(...)`: Made when the program is compiled, so using one costs nothing.
3. **`Option::is_some_and`**: True for `Some` whose value passes the test, false for `None`: here, "the `If-None-Match` header names this `ETag`".
4. **`SetResponseHeaderLayer::if_not_present`**: A tower-http layer that sets a header only if the route didn't set one, so personal routers get `no-store` and the menu keeps its own `Cache-Control`.
5. **A fixed-window key**, `now / window`: Integer division makes this minute its own key. The next minute is a new key starting from nothing, and `EXPIRE` only clears the old ones away.
6. **Integer division as a clock**, `window - now % window`: How long to wait, in seconds, until the current window ends — the `Retry-After` on a 429.

(The generic `get_or_load`, the two mutexes, `Arc::strong_count`, `#[serde(transparent)]` and `AsyncCommands` are [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]]'.)

## Your project so far
<!-- bite: b6fbfc9e-b6a4-431f-957e-2c44151c2cc0 -->

```text
mama-put/
├── src/
│   ├── main.rs                   ← SharedLimit on the limits Redis
│   ├── lib.rs                    ← no_store on orders, payments and auth
│   ├── http/
│   │   ├── caching.rs            ← NEW: cacheable (ETag, 304, Cache-Control), no_store
│   │   ├── shared_limit.rs       ← NEW: SharedLimit (fixed window in Redis, falls back to RateLimiter)
│   │   └── error.rs              ← Envelope.data is pub
│   ├── menu/
│   │   ├── service.rs            ← every write bumps "menu"
│   │   └── handlers.rs           ← list and get_one answer with cacheable
│   └── auth/handlers.rs          ← the login routes use SharedLimit
└── tests/
    ├── common/mod.rs             ← Settings.cache; SharedLimit::local
    └── caching.rs                ← NEW: 5 tests
```

Only the new or changed files of this part are shown. The cache module itself is [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]]'.

## Common mistakes
<!-- bite: f3d5a0de-3a58-4c78-b781-d548a74fb8af -->

1. **No TTL, because edits clear the cache.** One failed clear and the copy lives for ever. Always set a TTL.
2. **Bumping before writing.** A read in between keeps the old data under the new generation.
3. **Finding keys to delete with `KEYS`.** Slow, and it blocks Redis. Use generations.
4. **Personal responses without `no-store`.** Phones and shared computers keep them.
5. **Anything personal in a shared key.** Orders, payments, profiles, secrets: if it belongs to one person, it doesn't go in a cache everyone reads.

(Caching what a decision rests on, failing a request on a cache error, long cache timeouts, one Redis for copies and counters, caching whole responses, and keys from unchecked input are [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]]'.)

## Check your understanding
<!-- bite: d1b6027b-e9ad-4eb9-910f-1068addade04 -->

Try each one before you open the answer.

1. <!-- q: open id="31625c4c" -->
   How does one `INCR` make every cached list stale, without finding them?

   <details><summary>Answer</summary>

   Every menu key has the generation inside it. `INCR` changes the generation, so every request now builds different keys, which miss and load fresh data. The old keys are never read again and expire by their TTL.

   </details>

2. <!-- q: open id="8b9df452" -->
   Why must `add` write to Postgres *before* bumping the generation?

   <details><summary>Answer</summary>

   If it bumped first, a request between the bump and the write could load the old row and keep it under the new generation, for the whole TTL.

   </details>

3. <!-- q: mcq id="201fb96a" -->
   The cache Redis is down at the moment an edit bumps the generation, so the bump fails. How long can the old menu show?

   - [x] At most the copies' TTL — 10 seconds for the menu
   - [ ] Until the next edit
   - [ ] For ever, until Redis is restarted by hand
   - [ ] The edit itself fails with a 500

   <details><summary>Answer</summary>

   At most 10 seconds. `bump` logs its failure and carries on, and every copy still has its TTL underneath. That's why the TTL exists even though edits clear the cache: it's the backstop that limits how wrong the cache can ever be.

   </details>

4. <!-- q: open id="cb667cb2" -->
   What does a phone get for `GET /v2/menu` with an `If-None-Match` that matches, and what does it save?

   <details><summary>Answer</summary>

   A 304 with no body, so it uses its own copy. It saves downloading the menu, though the server still builds the body to fingerprint it.

   </details>

5. <!-- q: exact id="999727d7" answer="20" -->
   A guessing program uses all 10 login tries at 12:00:59, then 10 more the second the minute turns. How many tries did the fixed window allow in those two seconds?

   <details><summary>Answer</summary>

   20. A fixed window counts per minute, so the burst straddling the boundary gets both minutes' allowance. For a login limit that's fine: it still stops thousands of tries.

   </details>

6. <!-- q: mcq id="b164cddd" -->
   The limits Redis is down. What happens to the login limit?

   - [ ] It switches off until Redis is back (fail open)
   - [ ] Every login is refused (fail closed)
   - [x] Each copy falls back to its own in-memory limit from Security 1
   - [ ] Requests queue until Redis answers

   <details><summary>Answer</summary>

   Each copy falls back to its own in-memory limit. Failing open would switch off the limit exactly when someone has knocked Redis over; failing closed would lock every customer out. Per server, but still a limit, is the middle way.

   </details>

## Practice
<!-- bite: fa6ffdc0-523a-437f-bce6-8625ca19f51b -->

1. Above `OrderService::get`, write one sentence saying why orders aren't cached, using [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]]' table and step 8's list.
2. Write a test for `SharedLimit` against a real Redis, that runs only when `LIMITS_REDIS_URL` is set (`#[ignore]`, run with `cargo test -- --ignored`).
3. Add `Cache-Control: no-store` to `GET /v2/payments/{reference}` and check it in `nothing_personal_is_kept`. Is it already there? Why?

**Done when** an edit shows on the next read, a matching `If-None-Match` gets 304, eleven bad logins get a 429 counted in the limits Redis, stopping the cache Redis leaves the menu working, taking the `bump` out of `change` fails the two named tests (and putting it back passes), and `cargo test` passes.

## Before moving on
<!-- bite: 09bb0a6f-fbdb-48b4-bfe8-59c8cb96ded1 -->

The menu is fast now: one Redis read at lunchtime instead of a query, a 304 when the phone already has it, honest within a moment of every edit, and harmless when Redis is down. The login limit holds across every copy of the app.

Mama has one more printing problem before the kitchen screen: five thousand December flyers, and a promo link 71 characters long that nobody will type. Short links come next — codes that never clash, destinations checked, and the busiest link made the cheapest one to serve.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/051-short-links-1|Short Links 1]]. Base-62 codes from a sequence, allow-listed destinations, and answers of 302, 404 or 410.

## Related
<!-- bite: f0ba6487-23e9-4539-abeb-cafc30c69273 -->

- [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Previous: Caching with Redis 1]]
- [[backend/frameworks/axum/05-what-real-products-need/051-short-links-1|Next: Short Links 1]]
- [[backend/frameworks/net-http/05-what-real-products-need/046-caching-2|The same lesson in net/http]] — generations in Go, and the cancelled-load trap Rust doesn't have
- [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]] — the rate limit this lesson shares
- [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]] — the filters the cache keys are made from

## About this lesson
<!-- bite: f30ab8fa-ab27-4217-9540-96e51c0f5f68 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What keeping a cache honest is" bite, pictures, tagged quiz split from part 1, stale "lesson N" mentions now named links, `**Next:**` hand-off repointed to Short Links 1, About corrected) without running the code again.
- **Level:** Advanced. Lesson 50, part 2 of 2 on caching, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.88 or later (built and checked with 1.96), Axum 0.8, redis 1.8 and Redis 7. Covers generations for invalidation and why a TTL is still needed, `ETag`, 304, `Cache-Control` and `no-store`, a fixed-window rate limit in Redis with an in-memory fallback, what never to cache, and testing with an in-memory store, a broken store and a mutation check.
- **Written:** split from the old lesson *Caching* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12. Earlier part: [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]].
