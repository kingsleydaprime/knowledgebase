---
id: 67643dcb-c8df-4592-90b7-8741e12295df
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

**Caching means keeping a copy of an answer, so the next person who asks the same question gets the copy instead of the server working it out again.**

## Before you start
<!-- bite: f8a351a4-ae7b-4449-826e-77db743d5c46 -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/046-background-jobs-3|Background Jobs 3]], so the worker runs jobs (its photo job will need to clear the cache too), and `cargo test` passes.
2. Docker, or Redis installed on your computer.

After this lesson you will be able to:

1. Decide what to cache, and how old a copy may be, for each kind of data.
2. Run two Redis servers apart — one for copies that may be thrown away, one for counters that may not.
3. Write a cache-aside helper that survives Redis being down and turns a stampede into one query.
4. Cache the data in the service, never the whole response, so every version still shapes its own answer.

## What a cache is
<!-- bite: ca718fa8-bc0b-4820-a2d8-acf373220dba -->

Every phone that opens Mama Put asks for the menu, and every time Postgres works it out again — the same rows, sorted the same way, hundreds of times a minute at lunchtime. How do we keep the answer ready, so the next phone gets a copy instead of making the database work again? And how do we keep that copy honest, when the menu changes? Caching makes reads fast and saves the database, and it has one danger: a copy can be out of date. So a good cache has two parts, keeping copies and keeping them honest. In Mama Put, the menu is kept in Redis for ten seconds, every edit makes the old copies unreachable at once, and a broken cache only makes the app slower, never wrong.

This is part 1 of 2. Here we decide what may be cached and how stale is acceptable, and build the cache-aside helper. [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]] keeps the copies honest with generations, saves the download with HTTP caching, and shares the rate limits.

## Where we stopped
<!-- bite: 22759627-d561-43a4-9df6-5d4a85aed378 -->

Lunchtime at Mama Put. Every phone that opens the app asks for the menu, and every time, Postgres works it out again: the same rows, sorted the same way, hundreds of times a minute. The menu changes a few times a day.

And [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]] left a known weakness: the login limit lives in each copy of the app's memory. Run three copies, and a guessing program gets three times the tries. Restart one, and its counts are gone. Part 2 shares those counts.

## Think of it like this
<!-- bite: fda8a4f2-ec5f-4303-b652-8c8532889754 -->

Mama's regulars all ask the same question: "what do you have today?" She could walk to the kitchen and look in every pot each time. Instead, she writes the day's list on a board by the door. People read the board; Mama only walks to the kitchen when the board might be wrong.

The trick is wiping the board at the right moment. When the jollof runs out, she rubs it off straight away. And even if she forgets, she rewrites the whole board every so often, so it's never wrong for long.

The board is the cache. Rubbing it off is invalidation. Rewriting it every so often is the TTL.

**Where the picture stops working.** Mama has one board. Our app runs on several servers, and they must all read the same board, or one server shows jollof long after another has rubbed it off. That's why the copies live in Redis, which every server shares, and not in each server's memory.

## Terms used in this lesson
<!-- bite: 80fd6356-00ac-4ed0-821f-be76bc0b73bd -->

1. **Cache**: This is a store of copies of answers, kept to be handed out again. Ours is a Redis server.
2. **Hit** and **miss**: A hit is when the copy is there; a miss is when it isn't, and the real answer must be worked out.
3. **TTL**: This stands for **time to live**. It's how long a copy is kept before it's thrown away by itself.
4. **Cache-aside**: This is the most common way to use a cache: look for a copy; on a miss, ask the database, keep a copy, then answer.
5. **Invalidation**: This is making sure old copies stop being used once the real data changes.
6. **Stampede**: This is many requests missing the same key at the same moment, and all of them asking the database at once.
7. **Eviction**: This is the cache throwing copies away to make room when its memory is full.

(`ETag`, 304 and `Cache-Control` are [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]]' terms.)

## Step 1: what to cache, and how stale is OK
<!-- bite: faeb31b1-637e-42db-86c5-d69eede18296 -->

A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago". So the question for each thing is: **how old an answer can we live with?**

| Data | Read often? | Changes | Can be stale for | Cache? |
|---|---|---|---|---|
| Dish names, prices, photos | Very | A few times a day | Seconds, if edits clear it | Yes |
| `portionsLeft` | Very | Every order | About 10 seconds | Yes, with a short TTL |
| One customer's orders | A little | Often | Not at all | No |
| An order's payment status | Sometimes | Once | Not at all | No |
| The OpenAPI document | Rarely | Every deploy | Until the next deploy | Already built into the program ([[backend/frameworks/axum/03-designing-the-api-properly/028-api-docs-1|API Docs 1]]) |

The tricky one is `portionsLeft`. It changes every time someone orders. If the cache says "3 left" when really there's 1, is that dangerous?

No, and the reason matters. **The cache can show an old number; an order can't use one.** Placing an order runs [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]' guarded `UPDATE ... WHERE portions_left >= $2` on the real database. If the cached menu said 3 and there's really 1, Ada's order for 2 is refused, correctly, with `not-enough-portions`. The cache is for *showing*; decisions are made against Postgres.

So: cache the menu for 10 seconds, and clear it at once when staff edit a dish. Don't cache orders at all.

## What to install
<!-- bite: 4a153aa4-0e02-4cec-8509-3a3931210b26 -->

**Two Redis servers, not one.** A cache should throw away its least-used copies when it's full; they can always be made again. But rate-limit counters must *not* be thrown away: evict a guessing program's counter and it gets a fresh ten tries. One Redis server has one eviction policy for everything in it, so they get one each:

```bash
docker run -d --name mama-put-cache -p 6380:6379 redis:7 \
  redis-server --maxmemory 64mb --maxmemory-policy allkeys-lru --save ""
docker run -d --name mama-put-limits -p 6381:6379 redis:7 \
  redis-server --maxmemory 16mb --maxmemory-policy noeviction --save ""
```

1. **`--maxmemory 64mb`**: never use more than this.
2. **`--maxmemory-policy allkeys-lru`** for the cache: when full, delete the **l**east **r**ecently **u**sed keys. **`noeviction`** for the limits: when full, refuse new keys, and never delete one.
3. **`--save ""`**: don't write to disk. If either restarts empty, that's fine: the cache fills up again in seconds, and the limits start a new minute.

That's the general rule: **keep things you can't lose apart from things you can.** (The other subjects in this vault have a third Redis already, for their job queues. Ours are in Postgres, from [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-1|Background Jobs 1]].)

In `.env`:

```text
CACHE_REDIS_URL=redis://localhost:6380/0
LIMITS_REDIS_URL=redis://localhost:6381/0
```

And the Rust client:

```bash
cargo add redis --no-default-features --features tokio-comp,connection-manager
```

**`redis`** is the Redis client most Rust projects use. `tokio-comp` makes it work with Tokio, and `connection-manager` adds a connection that remakes itself when it breaks (step 2).

## Step 2: a cache-aside helper
<!-- bite: e4bfc056-ed2d-46ef-a24c-bb336505f02e -->

The cache needs three things from Redis: get a value, set a value with a TTL, and add one to a counter (step 4 is what that's for). As a trait, so tests can use a map. `src/cache/mod.rs` starts:

```rust
//! Copies of answers, kept for a few seconds so Postgres doesn't work them out again.
//! A broken cache makes the app slower, never broken.

mod memory;
mod redis_store;

use std::{
    collections::HashMap,
    sync::{Arc, Mutex},
    time::Duration,
};

use async_trait::async_trait;
use serde::{Serialize, de::DeserializeOwned};

pub use memory::MemoryStore;
pub use redis_store::{RedisStore, connect_lazily};

/// What the cache needs from wherever it keeps copies. Redis in real life; a map in tests.
#[async_trait]
pub trait CacheStore: Send + Sync {
    async fn get(&self, key: &str) -> Result<Option<Vec<u8>>, CacheError>;
    async fn set(&self, key: &str, value: &[u8], ttl: Duration) -> Result<(), CacheError>;
    /// Adds one to a number, starting from 0, and returns the new number.
    async fn incr(&self, key: &str) -> Result<i64, CacheError>;
}

/// The cache couldn't be reached, or answered nonsense. Never shown to a client.
#[derive(Debug, thiserror::Error)]
#[error("cache: {0}")]
pub struct CacheError(pub String);
```

The Redis side, `src/cache/redis_store.rs`:

```rust
use std::time::Duration;

use async_trait::async_trait;
use redis::{
    AsyncCommands, Client, RedisError,
    aio::{ConnectionManager, ConnectionManagerConfig},
};

use super::{CacheError, CacheStore};

/// A connection to Redis that's made on first use and remade when it breaks, with short timeouts:
/// a slow Redis must cost a request a fifth of a second at most, never a hang.
pub fn connect_lazily(url: &str) -> Result<ConnectionManager, RedisError> {
    let config = ConnectionManagerConfig::new()
        .set_connection_timeout(Some(Duration::from_millis(200)))
        .set_response_timeout(Some(Duration::from_millis(200)))
        .set_number_of_retries(0);
    Client::open(url)?.get_connection_manager_lazy(config)
}

/// Copies kept in Redis. Cheap to clone: every clone shares one connection.
#[derive(Clone)]
pub struct RedisStore {
    redis: ConnectionManager,
}

impl RedisStore {
    pub fn new(redis: ConnectionManager) -> Self {
        RedisStore { redis }
    }
}

fn failed(e: RedisError) -> CacheError {
    CacheError(e.to_string())
}

#[async_trait]
impl CacheStore for RedisStore {
    async fn get(&self, key: &str) -> Result<Option<Vec<u8>>, CacheError> {
        self.redis.clone().get(key).await.map_err(failed)
    }

    async fn set(&self, key: &str, value: &[u8], ttl: Duration) -> Result<(), CacheError> {
        let millis = u64::try_from(ttl.as_millis()).unwrap_or(u64::MAX).max(1);
        self.redis.clone().pset_ex(key, value, millis).await.map_err(failed)
    }

    async fn incr(&self, key: &str) -> Result<i64, CacheError> {
        self.redis.clone().incr(key, 1).await.map_err(failed)
    }
}
```

(The file isn't called `redis.rs`, because inside the `cache` module a module called `redis` and the crate called `redis` would have the same name.)

A `ConnectionManager` is one connection to Redis, shared by everything that clones it. Many requests can send commands over it at once (Redis answers them in order), so there's no pool to size. It's **lazy**: it doesn't connect until the first command, so the app starts even when Redis is down. And when the connection breaks, it remakes it on the next command.

The settings are the important part. A cache that answers in 200 milliseconds is barely worth having, so **200 ms is the most any one Redis call will wait**, connecting or answering. And **no retries**: I first set one retry, stopped Redis, and every menu read took 0.7 to 0.9 seconds, as each Redis call waited for a reconnect to fail twice. With no retries it was 70 ms. The next request tries again anyway.

Now the helper itself:

```rust
/// Cheap to clone: every clone shares one store and one set of loading lines.
#[derive(Clone)]
pub struct Cache {
    store: Arc<dyn CacheStore>,
    /// One line per key being loaded right now. The first in line loads; the rest wait, then read its copy.
    loading: Arc<Mutex<HashMap<String, Arc<tokio::sync::Mutex<()>>>>>,
}

impl Cache {
    pub fn new(store: Arc<dyn CacheStore>) -> Self {
        Cache { store, loading: Arc::default() }
    }

    /// A cache in this program's memory: for tests.
    pub fn in_memory() -> Self {
        Cache::new(Arc::new(MemoryStore::default()))
    }

    /// The copy kept under `key`, or else `load`'s answer, kept for `ttl` (plus up to a tenth, at random).
    /// Errors are passed on and never kept.
    pub async fn get_or_load<T, E, F, Fut>(&self, key: &str, ttl: Duration, load: F) -> Result<T, E>
    where
        T: Serialize + DeserializeOwned,
        F: FnOnce() -> Fut,
        Fut: Future<Output = Result<T, E>>,
    {
        if let Some(copy) = self.read(key).await {
            return Ok(copy);
        }
        // Everyone missing this key right now waits in one line. If the one loading gives up
        // (their request is dropped), their turn ends with it, and the next in line loads instead.
        let line = self.line_for(key);
        let turn = line.lock().await;
        let answer = match self.read(key).await {
            Some(copy) => Ok(copy), // loaded by whoever was ahead of us
            None => match load().await {
                Ok(value) => {
                    self.write(key, &value, ttl).await;
                    Ok(value)
                }
                Err(e) => Err(e),
            },
        };
        drop(turn);
        self.leave_line(key, &line);
        answer
    }

    /// The current number for a family of keys, like "menu". Every key in the family has it inside.
    pub async fn generation(&self, family: &str) -> i64 {
        match self.store.get(&format!("gen:{family}")).await {
            Ok(Some(bytes)) => String::from_utf8_lossy(&bytes).parse().unwrap_or(0),
            Ok(None) => 0,
            Err(e) => {
                tracing::warn!(family, cause = %e, "cache generation read failed");
                0
            }
        }
    }

    /// A new generation: every old key in the family is never read again, and soon expires.
    pub async fn bump(&self, family: &str) {
        if let Err(e) = self.store.incr(&format!("gen:{family}")).await {
            tracing::error!(family, cause = %e, "cache bump FAILED: old copies may show until they expire");
        }
    }

    async fn read<T: DeserializeOwned>(&self, key: &str) -> Option<T> {
        match self.store.get(key).await {
            Ok(Some(bytes)) => serde_json::from_slice(&bytes).ok(), // a copy we can't read is a miss
            Ok(None) => None,
            Err(e) => {
                tracing::warn!(key, cause = %e, "cache read failed, using the database");
                None
            }
        }
    }

    async fn write<T: Serialize>(&self, key: &str, value: &T, ttl: Duration) {
        let bytes = serde_json::to_vec(value).expect("cached values are always JSON");
        // Copies made at the same moment shouldn't all expire at the same moment.
        let random = f64::from(getrandom::u32().unwrap_or(0)) / f64::from(u32::MAX);
        if let Err(e) = self.store.set(key, &bytes, ttl + ttl.mul_f64(random / 10.0)).await {
            tracing::warn!(key, cause = %e, "cache write failed");
        }
    }

    fn line_for(&self, key: &str) -> Arc<tokio::sync::Mutex<()>> {
        self.loading.lock().unwrap().entry(key.to_owned()).or_default().clone()
    }

    /// The last one out takes the line away, so the map doesn't grow for ever.
    fn leave_line(&self, key: &str, line: &Arc<tokio::sync::Mutex<()>>) {
        let mut lines = self.loading.lock().unwrap();
        if Arc::strong_count(line) == 2 {
            lines.remove(key); // only the map and us still hold it
        }
    }
}
```

(`MemoryStore`, in `src/cache/memory.rs`, is the same three methods over a `HashMap` behind a `Mutex`, for tests.)

## Seeing cache-aside
<!-- bite: f6008fab-2d89-45b0-9e52-470393b175b5 -->

One menu read, hit and miss:

![Cache-aside: ask Redis first; a hit answers from the copy in about 3 ms; a miss asks Postgres (about 32 ms the first time), keeps a copy for 10 seconds, then answers; if Redis is down every read is a miss, logged, and Postgres answers, so the menu is slower, never wrong](../../../images/ax-cache-aside.svg)

Three protections are built in, each for a real failure.

**1. Redis down means slower, not broken.** `read` turns any error into a miss, with a log line; `write` and `bump` log and carry on. So when Redis can't be reached, every request goes to Postgres, exactly as before this lesson. The only cost is time.

**2. A stampede becomes one query.** Picture 12:30. The menu's copy expires. In the next 50 milliseconds, 200 requests miss. Without care, that's 200 identical queries hitting Postgres at once, at its busiest moment. So everyone who misses a key joins a **line** for it, a `tokio::sync::Mutex` kept per key. The first in line loads; the rest wait. When their turn comes, each reads the cache *again*, finds the copy the first one wrote, and never touches Postgres.

This line is where Rust differs most from Go. Go's version of this helper had a trap: the first caller's load ran on behalf of everyone waiting, so if *that* customer closed their app, the load was cancelled, and everyone waiting got "context canceled". The fix needed a special context that ignores cancelling. Here, there's nothing to fix. If the first caller's request is dropped, their future is dropped, and their `turn` (a `MutexGuard`) is dropped with it, which unlocks the line. The next in line reads, misses, and loads instead. Nobody else sees an error. Dropping is cancelling, and cleaning up after a cancel is just `Drop`.

`std::sync::Mutex` guards the map of lines, because it's held for a moment and never across an `.await`. `tokio::sync::Mutex` is each line, because it *is* held across `.await`: the whole load happens while it's locked. `leave_line` removes a line when nobody else holds it. `Arc::strong_count` counts the map's copy and ours, so 2 means nobody else is waiting.

## Seeing the line
<!-- bite: bafcc07f-0ff2-411a-968b-f206e9a18796 -->

The stampede at 12:30, with and without the line:

![200 requests miss the menu key in 50 ms: without a line, 200 identical queries hit Postgres at its busiest moment; with the line, the first request loads and writes the copy, the other 199 wait, then read the copy and never touch Postgres, so one query reaches the database; if the first request is dropped, its lock drops with it and the next in line loads instead](../../../images/ax-cache-line.svg)

**3. Jitter spreads out expiry.** Cache 50 things at the same moment with the same TTL, and they all expire at the same moment too: 50 misses together. A random extra, up to a tenth of the TTL, spreads them out.

And note what `get_or_load` is: a **method with type parameters of its own**, `T`, `E`, `F` and `Fut`, on a `Cache` that isn't generic at all. Go doesn't allow that (methods can't add type parameters there), so Go's version is a plain function. Rust does. `load` is any closure that returns a future: `|| async { ... }`, the closure-returning-a-future shape you'll see all through async Rust.

## Step 3: cache at the right layer
<!-- bite: 0784dbe9-dbe4-414b-8441-e6290e887b10 -->

Where does the cache go? Not around the whole HTTP response. v1 and v2 send different shapes for the same dish ([[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-1|Versioning 1]]), and field selection ([[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]) changes the shape again. Cache whole responses, and one day a v1 answer is handed to a v2 phone.

So we cache the **data**, in the menu service, and the version's shapes are made *after* the cache, on every request:

```text
request → handler → V::Dish::from(dish) ← MenuService → cache → store → Postgres
                                              ↑ cached here: the same dishes for everyone
```

In `src/menu/service.rs`:

```rust
/// How old a copy of the menu may be. Edits clear it at once; this is the backstop, and the limit
/// on how stale `portionsLeft` can get (orders don't clear it: see the lesson).
const MENU_TTL: Duration = Duration::from_secs(10);
```

and the reads:

```rust
    /// One page of dishes, and how many match in all. The same for everyone, so it's cached.
    pub async fn list(&self, filter: &DishFilter) -> Result<(Vec<Dish>, i64), MenuError> {
        let generation = self.cache.generation("menu").await;
        // Each different filter is a different answer, so it gets its own key: a hash of every field.
        let hash = Sha256::digest(format!("{filter:?}"));
        let key = format!("menu:{generation}:list:{}", hex::encode(&hash[..12]));
        self.cache.get_or_load(&key, MENU_TTL, || async { Ok(self.store.list(filter).await?) }).await
    }
```

```rust
    pub async fn get(&self, id: i64) -> Result<Dish, MenuError> {
        let key = format!("menu:{}:dish:{id}", self.cache.generation("menu").await);
        self.cache.get_or_load(&key, MENU_TTL, || async { self.store.find(id).await?.ok_or(MenuError::NotFound(id)) }).await
    }
```

(`MenuService::new` now takes the `Cache` too. `main` builds it from `CACHE_REDIS_URL`, and so does [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-1|Background Jobs 1]]' worker, because the photo job changes the menu and must clear the API's copies.)

A few things to see:

1. **Each different filter is a different answer**, so each gets its own key. `format!("{filter:?}")` writes out every field of the `DishFilter` (that's what `#[derive(Debug)]` gives it), and a SHA-256 hash of that text keeps the key a sensible length. The filter has already been checked by [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]]' `ValidatedQuery`, so there's a limited set of shapes. **Never build cache keys from raw, unchecked input**: a stranger could fill your cache with junk keys.
2. **Nothing about *who* is asking goes in the key.** The menu is the same for everyone. If a query ever depended on the caller ("dishes I've favourited"), it would need the user's id in the key, or, better, not be cached in a shared cache at all.
3. **Errors aren't kept.** `get`'s `load` turns "no such dish" into `MenuError::NotFound`, and `get_or_load` passes errors on without keeping them, so the next request asks again. (Keeping "not found" for a few seconds is called **negative caching**. It helps when attackers ask for missing ids on purpose. Add it when you need it.)
4. **The domain `Dish` is kept as JSON.** That needs `Serialize` and `Deserialize` on `Dish` (and `Kobo`, with `#[serde(transparent)]`, so it's just the number). [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-1|Versioning 1]] kept JSON out of domain types, and this doesn't break that rule: clients never see this JSON. It's our own copy, read back by the same program. If a deploy renames a field, copies made by the *old* program don't decode, `read` treats them as misses, and they're replaced. The 10-second TTL means that lasts seconds.
5. **`specials` goes through `list`** now, so it's cached too.
6. **The guarded `UPDATE` still decides orders.** `OrderService::place` reads the dish through `menu.get`, so it may see a cached dish. That's fine for its friendly early checks ("no such dish", "not available"). The plates are taken by [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]' guarded statement, which reads the real row.

## The Rust in this lesson
<!-- bite: 1fb75bcc-dfe8-45a5-86cf-40228635099c -->

1. **A generic method on a type that isn't generic**, `fn get_or_load<T, E, F, Fut>(&self, ...)`: Rust lets a method bring type parameters of its own.
2. **`F: FnOnce() -> Fut, Fut: Future<Output = Result<T, E>>`**, and calling it with **`|| async { ... }`**: A closure that, when called, gives back a future. It's how you pass "some async work, to run later" to a function.
3. **`std::sync::Mutex` and `tokio::sync::Mutex`, side by side**: The first for things held for a moment, never across `.await`; the second for things held *across* `.await`.
4. **A `MutexGuard` dropped by cancelling**: When a future is dropped, everything it owns is dropped, locks included. That's why a cancelled load can't block the line.
5. **`Arc::strong_count`**: How many `Arc`s point at the same value right now.
6. **`entry(key).or_default()`**: Gets a map's value for a key, putting in a fresh default one first if there isn't one.
7. **`#[serde(transparent)]`**: A wrapper type that turns into JSON as just its inner value: `Kobo(150000)` is `150000`.
8. **`format!("{filter:?}")`**: The `Debug` text of a value, with every field: here, the source of a cache key.
9. **`AsyncCommands`**: The redis crate's trait that gives a connection methods like `get`, `pset_ex` and `incr`. Their answer type is chosen by what you ask for, `Option<Vec<u8>>` or `i64`.
10. **A module named after a crate**: Inside `cache`, a module called `redis` would hide the `redis` crate, so it's `redis_store`.

## Your project so far
<!-- bite: 86dedadc-1e07-4e63-b42a-4e7745d5ed32 -->

```text
mama-put/
├── .env                          ← CACHE_REDIS_URL, LIMITS_REDIS_URL
├── Cargo.toml                    ← redis (tokio-comp, connection-manager)
├── src/
│   ├── main.rs                   ← a Cache on the cache Redis
│   ├── bin/worker.rs             ← the same Cache, so processed photos clear the API's copies
│   ├── cache/                    ← NEW
│   │   ├── mod.rs                ← CacheStore, Cache: get_or_load (lines per key), generation, bump, jitter
│   │   ├── redis_store.rs        ← RedisStore; connect_lazily with 200 ms timeouts and no retries
│   │   └── memory.rs             ← MemoryStore, for tests
│   ├── menu/
│   │   ├── service.rs            ← list and get through the cache
│   │   └── model.rs              ← Dish: Serialize, Deserialize (for the cache only)
│   └── money.rs                  ← Kobo: Serialize, Deserialize, transparent
```

Only the new and changed files of this part are shown.

## Common mistakes
<!-- bite: 2424756c-dba5-4b22-8bd8-1ac75ca71179 -->

1. **Caching what a decision rests on.** Show from the cache; decide from the database.
2. **A cache error that fails the request.** The cache is a shortcut, not the truth. Log it and use the database.
3. **Long timeouts, or retries, on the cache.** A cache that takes a second is worse than no cache.
4. **One Redis for copies and counters.** Eviction throws away counters too. Keep what you can't lose apart.
5. **Caching whole responses.** Versions and field selection change the shape. Cache the data; shape it per request.
6. **Cache keys from unchecked input.** Check first, then hash.

(No TTL because edits clear the cache is [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]]' — with generations, the TTL is the backstop.)

## Check your understanding
<!-- bite: f0f7661c-382c-4477-a069-fd1b53028ffa -->

Try each one before you open the answer.

1. <!-- q: open id="0c9b07a1" -->
   Why is it safe for the cached menu to show an old `portionsLeft`?

   <details><summary>Answer</summary>

   Because nothing is decided from it. An order takes plates with [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]' guarded `UPDATE` on the real row, so if the cache says 3 and there's 1, an order for 2 is refused correctly. The cache only shows.

   </details>

2. <!-- q: open id="2e6ac492" -->
   Redis is down. What happens to `GET /v2/menu`, and how long does it take?

   <details><summary>Answer</summary>

   It still answers 200. Every cache read fails within the 200 ms timeout, is logged and treated as a miss, and the request goes to Postgres. In practice it took about 70 ms.

   </details>

3. <!-- q: mcq id="e15c9592" -->
   200 requests miss the same key at once. How many queries reach Postgres?

   - [ ] 200, one per request
   - [ ] 20, one per line position
   - [x] One: the others wait in the key's line, then read the copy it wrote
   - [ ] None, because the cache answers "not found"

   <details><summary>Answer</summary>

   One. Everyone who misses joins the key's line; the first loads and writes the copy, and the rest, when their turn comes, read the cache again and find it.

   </details>

4. <!-- q: open id="ac9a5477" -->
   The first request in line closes its app half-way through the load. What do the others see, and why is there nothing to fix in Rust?

   <details><summary>Answer</summary>

   They see the menu. The dropped request's future is dropped, and its lock with it, so the next in line reads, misses and loads instead. In Rust, cancelling is dropping, and a lock is released on drop, so the cancel can't leave anyone stuck or pass its error on.

   </details>

5. <!-- q: mcq id="311113d0" -->
   Why do the rate-limit counters live in a different Redis from the cache?

   - [x] The cache must be allowed to evict when full, and an evicted counter gives a guessing program fresh tries
   - [ ] Redis can only hold one kind of key
   - [ ] Counters are too big for the cache server
   - [ ] The cache Redis is read-only

   <details><summary>Answer</summary>

   Because the cache must be allowed to evict when it's full, and counters must never be evicted: an evicted counter gives a guessing program fresh tries. One Redis server has one eviction policy.

   </details>

## Practice
<!-- bite: f4aeef13-3b72-4c6c-b460-d1037eb1321e -->

1. Add negative caching to `MenuService::get`: keep "no such dish" for 5 seconds. Write a test that a second request for a missing dish doesn't reach the store. (Hint: wrap a `MenuStore` that counts its calls.)
2. Count hits and misses: add two counters to `Cache`, and log them every minute from a task. A later lesson turns them into graphs.

**Done when** the second `GET /v2/menu` comes from Redis, stopping the cache Redis leaves the menu working (slower, with the warning in the log), twenty requests missing one key make one store call in a test, and `cargo test` passes.

## Before moving on
<!-- bite: d709cbad-be15-454e-856d-6ffef8161bfd -->

The menu reads now come from a copy: cache-aside in the service, a line against stampedes, and a broken Redis that only makes things slower. But one edit still leaves every copy it cannot find: when Mama changes the price of jollof, which of the hundred list keys that contain it must go? Part 2 answers that without finding any of them, and then stops phones having to download the menu at all.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]]. Generations that make a whole family unreachable with one `INCR`, `ETag` and 304s, `no-store` for anything personal, and the login limit shared across every copy.

## Related
<!-- bite: 07c656a3-794f-42c5-9b53-e08f47ac937d -->

- [[backend/frameworks/axum/05-what-real-products-need/048-payments-and-webhooks-5|Previous: Payments and Webhooks 5]]
- [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Next: Caching with Redis 2]]
- [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|The same lesson in net/http]] — `singleflight`, and the cancelled-load trap Rust doesn't have
- [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]] — the in-memory rate limit this lesson's second Redis will share

## About this lesson
<!-- bite: bc1f5b16-5e2e-476f-ac0a-aac1c808432c -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What a cache is" bite, pictures, tagged quiz split from part 2, stale "lesson N" mentions now named links, `**Next:**` hand-off, About corrected) without running the code again.
- **Level:** Advanced. Lesson 49, part 1 of 2 on caching, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8, redis 1.8 and Redis 7. Covers deciding what to cache and how stale is acceptable, two Redis servers for copies and counters, a lazy `ConnectionManager` with short timeouts and no retries, a cache-aside helper that fails open, a per-key line of async mutexes against stampedes and why cancelling needs no special care in Rust, jitter, and caching data rather than responses in the menu service.
- **Written:** split from the old lesson *Caching* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12. Part 2: [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]].
