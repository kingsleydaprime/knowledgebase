---
id: 142499ad-a400-4e6b-b2e3-1d192dccaec2
---

# Short Links 2: Hot Links, Click Counts and Many Servers

**A hot key is one cache key that gets a large share of all the traffic at once.**

## Before you start
<!-- bite: 25f9ec16-201f-4014-92bd-c52a3e5fd29b -->

You should have short links from [[backend/frameworks/axum/05-what-real-products-need/051-short-links-1|Short Links 1]] and `get_or_load` from [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Put a small cache inside each server in front of Redis, and say how stale it can be.
2. Cache "there's no such code" too, so made-up codes don't reach the database.
3. Count clicks in memory and write them once a second, knowing exactly what a crash can lose.

## What a hot key is
<!-- bite: e0e97b85-670b-40d3-9918-98fd8be94a0f -->

At 12:00 Mama's promo SMS reaches 20,000 phones. For the next few minutes, one short link gets 300 clicks a second, and every one of them waits for the same row in Postgres. How do we make the most popular link the cheapest one to serve? **A cache spreads load across many keys, but one key lives in one place, so a hot key makes one Redis (or one Postgres row) do all the work.** Today's promo link is Mama Put's hot key: most clicks at noon are for one code.

This is part 2 of 2. Part 1 made codes and redirects. Here we make the hot link cheap, from three servers, and count its clicks without a queue at one row.

## Where we stopped
<!-- bite: 23b36177-acc8-4130-a1d5-1acf85101d15 -->

Each redirect runs one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1 RETURNING url, expires_at, disabled_at
```

It's correct, and for a quiet link it's fine. At 300 a second on one link, two things go wrong:

1. **They queue.** An `UPDATE` locks its row until it commits. Three hundred updates of one row a second take turns, one at a time, and every redirect waits for the ones before it.
2. **They pile up.** Postgres never changes a row in place; each `UPDATE` writes a new copy and leaves the old one for the cleaner (`VACUUM`). 300 copies a second of one row is a lot of rubbish for one number.

The two jobs, finding the address and counting the click, need different fixes. Finding gets a cache. Counting gets written behind.

## Think of it like this
<!-- bite: 20db6efb-f80e-451d-966d-299eb027290d -->

When the December promo starts, Mama doesn't walk to her book for every customer asking "where's the promo?". She writes it on a card and gives one card to each of her three helpers at the counter. They answer from the card. Every half hour, each helper checks the card against the book.

And she doesn't write each sale in the book as it happens. Each helper keeps a tally on a scrap of paper, and every few minutes adds the tally to the book in one line.

**Where the picture stops working.** If a helper drops their scrap of paper, those sales are lost from the book, though the money is in the tin. For counting clicks, losing a second's worth is fine. For money, it would never be; that's why payments went in the ledger, one line at a time.

## Terms used in this lesson
<!-- bite: 042246e0-2463-49e6-882b-df8a137e6d4b -->

1. **Local cache**: This is a cache inside one server's own memory. It's the fastest there is, but each server has its own, and they don't know about each other.
2. **Two-level cache**: This is a local cache in front of a shared one (Redis), in front of the database.
3. **LRU (least recently used)**: This is a rule for a full cache: throw out the entry nobody has asked for in the longest time.
4. **Negative caching**: This is caching the answer "not found", so repeated asks for something that doesn't exist don't reach the database.
5. **Write-behind**: This is writing changes to memory first and to the database later, in batches.

## Step 1: a cache in each server
<!-- bite: 4028dfbc-35ac-413b-9887-1b4e1c700a63 -->

Caching with Redis 1's `get_or_load` puts the link in Redis. That takes the load off Postgres, but now Redis gets all 300 requests a second for one key. Redis can take that, but it's a network trip on every click, and with Redis split over several nodes, one key always lives on one node: a hot key is one busy node.

So each server keeps the hottest links in its own memory too. `src/cache/local.rs`, beside the Redis store:

```rust
//! A small cache in this server's own memory: a size limit, a short TTL, least-recently-used out first.

use std::{
    collections::{HashMap, VecDeque},
    time::{Duration, Instant},
};

pub struct LocalCache<V> {
    map: HashMap<String, (V, Instant)>,
    /// Keys in the order they were last used. The front is the least recently used.
    order: VecDeque<String>,
    capacity: usize,
    ttl: Duration,
}

impl<V: Clone> LocalCache<V> {
    pub fn new(capacity: usize, ttl: Duration) -> Self {
        LocalCache { map: HashMap::new(), order: VecDeque::new(), capacity, ttl }
    }

    /// The copy for `key`, if it's there and not too old. Using it makes it the most recent.
    pub fn get(&mut self, key: &str, now: Instant) -> Option<V> {
        let (value, until) = self.map.get(key)?;
        if *until <= now {
            self.forget(key);
            return None;
        }
        let value = value.clone();
        self.order.retain(|k| k != key);
        self.order.push_back(key.to_owned());
        Some(value)
    }

    pub fn set(&mut self, key: String, value: V, now: Instant) {
        self.forget(&key);
        self.map.insert(key.clone(), (value, now + self.ttl));
        self.order.push_back(key);
        if self.map.len() > self.capacity {
            let oldest = self.order.pop_front().expect("a full cache has a front");
            self.map.remove(&oldest);
        }
    }

    pub fn delete(&mut self, key: &str) {
        self.forget(key);
    }

    fn forget(&mut self, key: &str) {
        self.map.remove(key);
        self.order.retain(|k| k != key);
    }
}
```

`now` is passed in, so a test can move time forward without waiting. The service keeps one behind the `std` mutex [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]] taught: held for a moment, never across an `.await`.

## Step 1: how the local cache works
<!-- bite: c30ed7d2-0696-4ab6-aa8c-da9280b82ea5 -->

Three ideas in a few lines.

1. **Two structures say the same thing two ways.** The `HashMap` answers "what is it and until when"; the `VecDeque` remembers the order keys were used. Front of the deque is least recently used, so a full cache throws that one out — an LRU, with no extra crate.
2. **A size limit.** 1,000 links at a few hundred bytes each is well under a megabyte. Without a limit, a local cache is a memory leak.
3. **A short TTL.** Each server's copy lives 30 seconds. That's the honest answer to "how stale can it be": when staff disable a link, a server may keep redirecting for up to 30 seconds. For a promo link, that's fine. (A later lesson's pub/sub to every server would end that early; see Practice in [[backend/frameworks/axum/05-what-real-products-need/054-real-time-2|Real-time Updates 2]].)

## Step 2: two levels, and "not found"
<!-- bite: 0dc155f0-b88b-4437-b7de-fcf700095b99 -->

First, the Redis level needs two TTLs: an hour for a real link, a minute for "not found". `get_or_load` grows a sibling in `src/cache/mod.rs` — the old one calls it with a fixed TTL, so the menu's call sites don't change:

```rust
pub async fn get_or_load<T, E, F, Fut>(&self, key: &str, ttl: Duration, load: F) -> Result<T, E>
where
    T: Serialize + DeserializeOwned,
    F: FnOnce() -> Fut,
    Fut: Future<Output = Result<T, E>>,
{
    self.get_or_load_with(key, |_| ttl, load).await
}
```

and inside `get_or_load_with`, the one changed line is where the copy is written with the TTL for *this* value: `self.write(key, &value, ttl_for(&value)).await`.

Disabling a link also needs `delete`, which the trait gains — `DEL` in Redis, a remove in the memory store, and a `Cache::delete` that logs and carries on, exactly like `bump`.

The service now looks in three places, fastest first. The cached thing is the link's **facts**, tagged so "missing" can be cached as a value instead of an error:

```rust
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "camelCase")]
pub enum CachedLink {
    Live { url: String, expires_at: Option<String>, disabled: bool },
    Missing,
}

async fn find(&self, code: &str) -> Result<CachedLink, LinkError> {
    {
        let mut local = self.local.lock().unwrap();
        if let Some(hit) = local.get(code, Instant::now()) {
            return Ok(hit);
        }
    } // the lock is dropped before any .await, as always with std mutexes
    let value = self
        .cache
        .get_or_load_with(
            &format!("link:{code}"),
            |v| match v {
                CachedLink::Missing => Duration::from_secs(60),
                CachedLink::Live { .. } => Duration::from_secs(3600),
            },
            || async {
                Ok(self.store.find_by_code(code).await?.map(|f| CachedLink::Live {
                    url: f.url,
                    expires_at: f.expires_at,
                    disabled: f.disabled,
                }).unwrap_or(CachedLink::Missing))
            },
        )
        .await?;
    self.local.lock().unwrap().set(code.to_owned(), value.clone(), Instant::now());
    Ok(value)
}
```

Two choices to notice:

1. **We cache the link, not the answer.** The cache holds the address and its end date; *whether it has ended* is checked on every click, against the clock. So a promo ending at 18:00 ends at 18:00, not up to an hour later when the cached copy expires.
2. **"Missing" is cached too.** Someone trying codes one after another (`4c93`, `4c94`, ...) would otherwise send every guess to Postgres. Now each code costs one database read, then comes from memory for a minute. This is the negative caching [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]] deferred, arriving exactly where it's needed: the load returns `Missing` as an `Ok`, so `get_or_load_with` keeps it. (A brand-new link can't be hidden for long: its "missing" copies expire in a minute, and creates are rare.)

The store gains `find_by_code` — part 1's `follow` statement without the click-counting `UPDATE`, returning the url, expiry and disabled flag `find` caches.

When staff disable a link, the service writes Postgres first, then deletes `link:<code>` from Redis and from its own local cache. The other servers' local copies end within 30 seconds.

## Seeing the hot link
<!-- bite: 5450fe48-b85b-4431-8b6a-e76f40230704 -->

One minute of the promo, and how many requests reach each level.

![Today's promo at 300 redirects a second for a minute: 18,000 redirects; each of 3 servers keeps the code in its own memory for 30 seconds, so Redis is asked 6 times; Redis keeps it for an hour, so Postgres is asked once; Redis alone would have had all 18,000 on one key](../../../images/ax-hot-link.svg)

## Step 3: counting clicks behind
<!-- bite: a5880683-73ba-41e7-bfc0-f3356c88fdbc -->

Now the counting. Instead of an `UPDATE` per click, each server adds clicks up in memory and writes them all once a second, in one statement. `src/links/clicks.rs`:

```rust
//! Clicks counted in memory, written to Postgres once a second in one statement.
//! A crash loses at most the last second's counts on that one server — fine for clicks, never for money.

pub struct ClickCounter {
    pending: Arc<Mutex<HashMap<String, i64>>>,
    stop_tx: watch::Sender<bool>,
    task: Mutex<Option<JoinHandle<()>>>,
}

impl ClickCounter {
    pub fn new(pool: PgPool) -> Self {
        let pending = Arc::new(Mutex::new(HashMap::new()));
        let (stop_tx, mut stop_rx) = watch::channel(false);
        let task = {
            let pending = pending.clone();
            tokio::spawn(async move {
                loop {
                    tokio::select! {
                        _ = tokio::time::sleep(Duration::from_secs(1)) => flush(&pool, &pending).await,
                        _ = stop_rx.changed() => break,
                    }
                }
                flush(&pool, &pending).await; // the last counts, on a polite stop
            })
        };
        ClickCounter { pending, stop_tx, task: Mutex::new(Some(task)) }
    }

    pub fn count(&self, code: &str) {
        *self.pending.lock().unwrap().entry(code.to_owned()).or_insert(0) += 1;
    }

    pub async fn stop(&self) {
        let _ = self.stop_tx.send(true);
        if let Some(task) = self.task.lock().await.take() {
            let _ = task.await;
        }
    }
}

async fn flush(pool: &PgPool, pending: &Arc<Mutex<HashMap<String, i64>>>) {
    let batch = std::mem::take(&mut *pending.lock().unwrap());
    if batch.is_empty() {
        return;
    }
    let codes: Vec<String> = batch.keys().cloned().collect();
    let counts: Vec<i64> = batch.values().copied().collect();
    let written = sqlx::query!(
        r#"UPDATE links SET clicks = clicks + x.n
             FROM unnest($1::text[], $2::bigint[]) AS x(code, n)
            WHERE links.code = x.code"#,
        &codes,
        &counts,
    )
    .execute(pool)
    .await;
    if let Err(e) = written {
        // Postgres down for a moment: the counts wait in memory and go next second.
        let mut pending = pending.lock().unwrap();
        for (code, n) in batch {
            *pending.entry(code).or_insert(0) += n;
        }
        tracing::warn!(cause = %e, "click flush failed; counts kept for the next second");
    }
}
```

## Step 3: what the counter does
<!-- bite: b2a9f943-9de3-4200-b1f6-99274521c47d -->

1. **`unnest` turns two arrays into rows.** `unnest(['4c92','4c93'], [287, 3])` is a little table of two rows, and the `UPDATE ... FROM` adds each count to its link. A thousand different links still make one statement.
2. **A fresh map before writing.** `std::mem::take` swaps the pending map for an empty one in one move. Clicks that arrive while the write is happening go into the new map, so none are counted twice or dropped.
3. **A failed write puts its counts back.** Postgres is unreachable for a moment, so the batch goes back into the map and flushes next second.
4. **`stop()` flushes.** A `tokio::sync::watch` flag ends the task, which flushes once more before finishing. The server's graceful shutdown calls it — until then, Ctrl+C loses up to a second of clicks. (Shutdown itself is [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]' territory.)

The redirect route now does `clicks.count(code)` and never waits for it. A click costs a mutex lock and a map update.

## Step 3: what a crash costs
<!-- bite: 9922044a-a93a-4e5d-a58f-a49dc3209706 -->

Be exact about the trade, because write-behind always loses something.

If a server crashes, it loses the clicks it counted since its last flush: at most one second's worth, on that one server. At 300 clicks a second over 3 servers, that's about 100 clicks. The redirects all happened; only the count is a little low.

That's a fine trade for a click count. It would be a terrible one for money, which is why `settle` never batches and the ledger is written in the same transaction as the payment.

## Seeing the clicks written behind
<!-- bite: fed9faaf-1021-456e-806b-cf7bb819e598 -->

300 clicks a second, and what reaches Postgres.

![300 clicks a second over 3 servers: each server adds clicks in memory and writes them once a second in one UPDATE, so Postgres gets 3 statements a second instead of 300; a server that crashes loses at most its last second, about 100 clicks; one stopped politely flushes first and loses none](../../../images/ax-click-flush.svg)

## Step 4: the redirect now
<!-- bite: f0340037-1c90-4260-9501-446a75c692f8 -->

With both changes, the route from part 1 becomes — `follow` is `find`, the ended check, and (for links that exist) the count:

```rust
async fn redirect(State(links): State<LinkService>, Path(code): Path<String>) -> Response {
    if !code_shape(&code) {
        return html(StatusCode::NOT_FOUND, not_found_page());
    }
    match links.follow(&code).await {
        Followed::Missing => html(StatusCode::NOT_FOUND, not_found_page()),
        Followed::Ended => html(StatusCode::GONE, ended_page(&links.public_url)),
        Followed::Ok(url) => { /* the same hand-built 302 as part 1 */ }
    }
}
```

Made-up codes aren't counted (there's no row to add them to). Clicks on an ended link are: someone did open it, and Mama may want to know the flyers are still being read.

`GET /v2/links/{code}/stats` (behind `LinksWrite`) reads `clicks` from Postgres and says the number may be up to a second behind. If Mama ever wants clicks per hour or per area, that's not a counter's job; each click would become an event, and a separate store would add them up.

## Step 5: testing
<!-- bite: 0767618b-2f5a-453e-8d8a-2a23ca0d69a0 -->

Three tests, none of them slow:

1. **`LocalCache`**, with passed-in instants: an entry is there at 29 seconds and gone at 31; with a capacity of 2, using `a` then setting `c` throws out `b`, not `a`.
2. **The click counter**, against the test database: 5 clicks on one code and 2 on another, one flush, and the rows say 5 and 2. (The merge-back path is exercised by flushing against a pool whose database is stopped — an `#[ignore]`d test you run by hand.)
3. **The route**, through `TestApp` with its in-memory cache and a store wrapper that counts `find_by_code` calls: 10 redirects of one code read the database once; a disabled link answers `410` after its entries are deleted; an unknown code opened twice reaches the database once.

## The Rust in this lesson
<!-- bite: 4413183e-6c81-4e08-a4ca-88ea75a22c73 -->

1. **`VecDeque` as the order half of an LRU**: `retain` + `push_back` on use, `pop_front` on eviction. The map answers questions; the deque remembers recency.
2. **`Instant` passed in**: `get(key, now)` and `set(key, value, now)` take the time as an argument, so tests move time without waiting — the same trick as the fixed clock in [[backend/frameworks/axum/04-who-can-do-what/039-testing-1|Testing 1]].
3. **`std::mem::take`**: Swaps a map out for an empty one, leaving the value in your hands — the fresh-map-before-writing move, in one call.
4. **`tokio::sync::watch`**: A flag many readers can watch: the counter's task waits on `changed()`, and `stop()` flips it.
5. **`unnest($1::text[], $2::bigint[])`**: Two `Vec`s bound as Postgres arrays become rows the `UPDATE ... FROM` can add from.
6. **A tagged enum as a cached value**: `CachedLink::Missing` serialises to `{"kind":"missing"}`, so "not found" is a value `get_or_load_with` can keep — with its own shorter TTL.

## Your project so far
<!-- bite: b8df5dc8-08ec-41c3-8e79-bac990857c18 -->

```text
mama-put/
├── src/
│   ├── main.rs                   ← the click counter joins the graceful shutdown
│   ├── cache/
│   │   ├── mod.rs                ← get_or_load_with (a TTL per value); Cache::delete
│   │   └── local.rs              ← NEW: LocalCache — size limit, TTL, least recently used out first
│   └── links/
│       ├── service.rs            ← find(): local, then Redis, then Postgres; "missing" cached for 60 s
│       ├── clicks.rs             ← NEW: count() in memory, one UPDATE ... unnest a second, counts kept on failure
│       ├── handlers.rs           ← GET /v2/links/{code}/stats
│       └── store.rs              ← find_by_code; set_disabled
```

Only the new and changed files of this part are shown.

## Common mistakes
<!-- bite: 7b7e81f4-a652-403d-a832-b12f89ebca4f -->

1. **A local cache with no size limit.** It grows until the server runs out of memory. Always cap it.
2. **Caching the decision instead of the facts.** Cache "ok, go to X" and an expired promo keeps working until the cache expires. Cache the link and decide on each click.
3. **Not caching "not found".** Anyone guessing codes then reaches the database on every guess.
4. **An `UPDATE` per click on a hot row.** Every click waits for the one before. Count in memory, write in batches.
5. **Write-behind for things that must not be lost.** Counts can lose a second. Money, orders and anything a customer was promised can't.
6. **Holding the local cache's mutex across an `.await`.** `std` mutexes are for moments; the lock is dropped before the Redis call, every time.

## Check your understanding
<!-- bite: 68bf63f3-f6ae-4830-a16d-53ce7122191a -->

Try each one before you open the answer.

1. <!-- q: open id="44443f6d" -->
   A promo gets 300 redirects a second for 60 seconds, spread over 3 servers. Each server's local cache keeps the link for 30 seconds, and Redis keeps it for an hour. How many redirects are there, how many reach Redis, and how many reach Postgres?

   <details><summary>Answer</summary>

   300 × 60 = 18,000 redirects. Each server asks Redis once per 30-second window, and 60 seconds is 2 windows, so 3 × 2 = 6 reach Redis. Redis keeps it for an hour, so Postgres is asked once.

   </details>

2. <!-- q: mcq id="b7ea43cd" -->
   Staff disable the promo link. Server A handled the request and deleted its own copy. How long can servers B and C keep redirecting it?

   - [x] Up to 30 seconds, until their local copies expire
   - [ ] Up to an hour, until Redis's copy expires
   - [ ] Not at all; every server stops at once
   - [ ] Until they are restarted

   <details><summary>Answer</summary>

   Up to 30 seconds. The service deleted the Redis copy, so B and C will load the disabled link the next time they go to Redis, which is when their 30-second local copies expire.

   </details>

3. <!-- q: open id="cf7ca352" -->
   300 clicks a second are spread evenly over 3 servers, and each flushes once a second. How many `UPDATE` statements a second reach Postgres, and how many clicks can one server's crash lose at most?

   <details><summary>Answer</summary>

   3 statements a second, one per server, instead of 300. Each server handles 100 clicks a second, so a crash loses at most about 100: the clicks since its last flush.

   </details>

4. <!-- q: mcq id="a93fb929" -->
   Why does `find` cache `CachedLink::Missing` for codes that don't exist?

   - [x] So someone trying made-up codes reaches the database once per code, not once per try
   - [ ] So the 404 page loads faster for real customers
   - [ ] Because Redis can't store null
   - [ ] So deleted links come back automatically

   <details><summary>Answer</summary>

   A scanner trying codes, or a bot retrying a typo, would otherwise send every request to Postgres. Caching "not found" stops that. Its TTL is kept short (60 seconds) so a new link isn't hidden for long.

   </details>

5. <!-- q: mcq id="0fbe2315" -->
   The promo ends at 18:00, and its link was cached at 17:55 for an hour. What happens at 18:01?

   - [x] 410, because the end date is checked on every click
   - [ ] 302 until 18:55, when the cache expires
   - [ ] 404, because the cache is deleted at 18:00
   - [ ] 302, because cached links never end

   <details><summary>Answer</summary>

   410. The cache holds the link's facts, including `expires_at`, not the decision. Every click compares `expires_at` with the clock, so the promo ends on time.

   </details>

## Practice
<!-- bite: 3b94840c-4350-4f11-a2cf-8c61b49a6041 -->

1. Add `LocalCache` with its tests, the two-level `find`, and the click counter.
2. Change the redirect route, and call `clicks.stop()` when the server stops.
3. Load-test one code with `npx autocannon -c 50 -d 20 http://localhost:8080/l/<code>` (autocannon follows no redirects by default, so you measure only our server).

**Done when** the tests pass; during the load test, Postgres's `pg_stat_statements` (or a log of queries) shows about one `UPDATE ... unnest` a second per server instead of one per click; the click count after the test is within a second's worth of autocannon's total; and a disabled link answers `410` from every server within 30 seconds.

## Before moving on
<!-- bite: ccc0b38d-d317-4213-b372-eb27b9af5531 -->

The busiest link is now the cheapest: answered from each server's own memory, with Postgres asked about once an hour, and its clicks counted with one write a second.

Look at what's still slow, though. The kitchen screen. The cooks still have to *refresh* to see new orders, and in a lunch rush a paid order can sit unseen for a minute. Caching made reads faster. The kitchen doesn't want faster reads; it wants to be **told** the moment something changes.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/053-real-time-1|Real-time Updates 1]]. Polling, SSE and WebSockets compared, and a stream that tells the kitchen the moment an order is paid.

## Related
<!-- bite: e818152d-ac6e-4bfe-8297-5004a716df4b -->

- [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]]: local caches and a shared cache across three servers
- [[backend/09-caching/08-distributed-caching-2/index|Distributed Caching 2]]: keys spread over cache nodes, and the hot key
- [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]]: what write-behind loses, measured
- [[backend/frameworks/axum/05-what-real-products-need/051-short-links-1|Previous: Short Links 1]]

## About this lesson
<!-- bite: 103ef85c-f3f0-4c90-807f-033511a39252 -->

- **Not run yet:** written from the [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|Express version]] in Rust on 2026-12-12, without running the code. Listed in the live-runs checks for this batch.
- **Level:** Intermediate → Advanced. Lesson 52, part 2 of 2 on short links, in [[backend/frameworks/axum/index|Axum]]. Covers hot keys, a local LRU cache with a TTL in front of Redis, negative caching with a shorter TTL, caching facts rather than decisions, click counts written behind with `UPDATE ... FROM unnest` from a spawned task, and exactly what a crash loses.
