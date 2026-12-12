---
id: 67643dcb-c8df-4592-90b7-8741e12295df
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

**Caching means keeping a copy of an answer, so the next person who asks the same question gets the copy instead of the server working it out again.** It makes reads fast and saves the database, and it has one danger: a copy can be out of date. So a good cache has two parts, keeping copies and keeping them honest. In Mama Put, the menu is kept in Redis for ten seconds, every edit makes the old copies unreachable at once, and a broken cache only makes the app slower, never wrong.

## Before you start
<!-- bite: f8a351a4-ae7b-4449-826e-77db743d5c46 -->

You should have:

1. Finished [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|lesson 18]], so the worker runs jobs and `cargo test` runs 60 tests.
2. Docker, or Redis installed on your computer.

After this lesson you will be able to:

1. Decide what to cache, and how old a copy may be, for each kind of data.
2. Write a cache-aside helper that survives Redis being down and turns a stampede into one query.
3. Keep the cache honest with generations, and know why every copy still needs a TTL.
4. Use HTTP caching (`ETag`, 304, `Cache-Control`) so phones often don't download the menu at all.
5. Share rate limits across every copy of the app, with a fallback.
6. Say what must never go in a cache, and test the cache.

## Where we stopped
<!-- bite: 22759627-d561-43a4-9df6-5d4a85aed378 -->

Lunchtime at Mama Put. Every phone that opens the app asks for the menu, and every time, Postgres works it out again: the same rows, sorted the same way, hundreds of times a minute. The menu changes a few times a day.

And lesson 14 left a known weakness: the login limit lives in each copy of the app's memory. Run three copies (lesson 38 will), and a guessing program gets three times the tries. Restart one, and its counts are gone.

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
8. **`ETag`**: This is a short fingerprint of a response's body, sent as a header. A client that already has a copy sends it back in `If-None-Match`, and if nothing changed, the answer is **304 Not Modified** with no body.

## Step 1: what to cache, and how stale is OK
<!-- bite: faeb31b1-637e-42db-86c5-d69eede18296 -->

A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago". So the question for each thing is: **how old an answer can we live with?**

| Data | Read often? | Changes | Can be stale for | Cache? |
|---|---|---|---|---|
| Dish names, prices, photos | Very | A few times a day | Seconds, if edits clear it | Yes |
| `portionsLeft` | Very | Every order | About 10 seconds | Yes, with a short TTL |
| One customer's orders | A little | Often | Not at all | No |
| An order's payment status | Sometimes | Once | Not at all | No |
| The OpenAPI document | Rarely | Every deploy | Until the next deploy | Already built into the program (lesson 11) |

The tricky one is `portionsLeft`. It changes every time someone orders. If the cache says "3 left" when really there's 1, is that dangerous?

No, and the reason matters. **The cache can show an old number; an order can't use one.** Placing an order runs lesson 8's guarded `UPDATE ... WHERE portions_left >= $2` on the real database. If the cached menu said 3 and there's really 1, Ada's order for 2 is refused, correctly, with `not-enough-portions`. The cache is for *showing*; decisions are made against Postgres.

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

That's the general rule: **keep things you can't lose apart from things you can.** (The other subjects in this vault have a third Redis already, for their job queues. Ours are in Postgres, from lesson 18.)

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

Three protections are built in, each for a real failure.

**1. Redis down means slower, not broken.** `read` turns any error into a miss, with a log line; `write` and `bump` log and carry on. So when Redis can't be reached, every request goes to Postgres, exactly as before this lesson. The only cost is time.

**2. A stampede becomes one query.** Picture 12:30. The menu's copy expires. In the next 50 milliseconds, 200 requests miss. Without care, that's 200 identical queries hitting Postgres at once, at its busiest moment. So everyone who misses a key joins a **line** for it, a `tokio::sync::Mutex` kept per key. The first in line loads; the rest wait. When their turn comes, each reads the cache *again*, finds the copy the first one wrote, and never touches Postgres.

This line is where Rust differs most from Go. Go's version of this helper had a trap: the first caller's load ran on behalf of everyone waiting, so if *that* customer closed their app, the load was cancelled, and everyone waiting got "context canceled". The fix needed a special context that ignores cancelling. Here, there's nothing to fix. If the first caller's request is dropped, their future is dropped, and their `turn` (a `MutexGuard`) is dropped with it, which unlocks the line. The next in line reads, misses, and loads instead. Nobody else sees an error. Dropping is cancelling, and cleaning up after a cancel is just `Drop`.

`std::sync::Mutex` guards the map of lines, because it's held for a moment and never across an `.await`. `tokio::sync::Mutex` is each line, because it *is* held across `.await`: the whole load happens while it's locked. `leave_line` removes a line when nobody else holds it. `Arc::strong_count` counts the map's copy and ours, so 2 means nobody else is waiting.

**3. Jitter spreads out expiry.** Cache 50 things at the same moment with the same TTL, and they all expire at the same moment too: 50 misses together. A random extra, up to a tenth of the TTL, spreads them out.

And note what `get_or_load` is: a **method with type parameters of its own**, `T`, `E`, `F` and `Fut`, on a `Cache` that isn't generic at all. Go doesn't allow that (methods can't add type parameters there), so Go's version is a plain function. Rust does. `load` is any closure that returns a future: `|| async { ... }`, the closure-returning-a-future shape you'll see all through async Rust.

## Step 3: cache at the right layer
<!-- bite: 0784dbe9-dbe4-414b-8441-e6290e887b10 -->

Where does the cache go? Not around the whole HTTP response. v1 and v2 send different shapes for the same dish (lesson 10), and field selection (lesson 9) changes the shape again. Cache whole responses, and one day a v1 answer is handed to a v2 phone.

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

(`MenuService::new` now takes the `Cache` too. `main` builds it from `CACHE_REDIS_URL`, and so does lesson 18's worker, because the photo job changes the menu and must clear the API's copies.)

A few things to see:

1. **Each different filter is a different answer**, so each gets its own key. `format!("{filter:?}")` writes out every field of the `DishFilter` (that's what `#[derive(Debug)]` gives it), and a SHA-256 hash of that text keeps the key a sensible length. The filter has already been checked by lesson 9's `ValidatedQuery`, so there's a limited set of shapes. **Never build cache keys from raw, unchecked input**: a stranger could fill your cache with junk keys.
2. **Nothing about *who* is asking goes in the key.** The menu is the same for everyone. If a query ever depended on the caller ("dishes I've favourited"), it would need the user's id in the key, or, better, not be cached in a shared cache at all.
3. **Errors aren't kept.** `get`'s `load` turns "no such dish" into `MenuError::NotFound`, and `get_or_load` passes errors on without keeping them, so the next request asks again. (Keeping "not found" for a few seconds is called **negative caching**. It helps when attackers ask for missing ids on purpose. Add it when you need it.)
4. **The domain `Dish` is kept as JSON.** That needs `Serialize` and `Deserialize` on `Dish` (and `Kobo`, with `#[serde(transparent)]`, so it's just the number). Lesson 10 kept JSON out of domain types, and this doesn't break that rule: clients never see this JSON. It's our own copy, read back by the same program. If a deploy renames a field, copies made by the *old* program don't decode, `read` treats them as misses, and they're replaced. The 10-second TTL means that lasts seconds.
5. **`specials` goes through `list`** now, so it's cached too.
6. **The guarded `UPDATE` still decides orders.** `OrderService::place` reads the dish through `menu.get`, so it may see a cached dish. That's fine for its friendly early checks ("no such dish", "not available"). The plates are taken by lesson 8's guarded statement, which reads the real row.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/049-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]].

## About this lesson
<!-- bite: bc1f5b16-5e2e-476f-ac0a-aac1c808432c -->

Part 1 of 2 of the old lesson *Caching*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/05-what-real-products-need/049-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]] until it is brought to the standard.
