---
id: 7df60c70-ed2f-49f4-9100-11f92414bc9e
---

# Short Links 2: Hot Links, Click Counts and Many Servers

**A hot key is one cache key that gets a large share of all the traffic at once.**

## Before you start
<!-- bite: b0b42b0d-1b7e-4122-9516-faf9c2d02c61 -->

You should have short links from [[backend/frameworks/spring-boot/05-what-real-products-need/048-short-links-1|Short Links 1]] and `Cache.getOrLoad` from [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Put a small cache inside each server in front of Redis, and say how stale it can be.
2. Cache "there's no such code" too, so made-up codes don't reach the database.
3. Count clicks in memory and write them once a second, knowing exactly what a crash can lose.

## What a hot key is
<!-- bite: e556a175-41fe-4daa-9174-0ec56876e41f -->

At 12:00 Mama's promo SMS reaches 20,000 phones. For the next few minutes, one short link gets 300 clicks a second, and every one of them waits for the same row in Postgres. How do we make the most popular link the cheapest one to serve? A cache spreads load across many keys, but one key lives in one place, so a hot key makes one Redis (or one Postgres row) do all the work. Today's promo link is Mama Put's hot key: most clicks at noon are for one code.

This is part 2 of 2. Part 1 made codes and redirects. Here we make the hot link cheap, from three servers, and count its clicks without a queue at one row.

## Where we stopped
<!-- bite: 3f9fa217-8349-4409-a73f-491154f01c3f -->

Each redirect runs one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = :code RETURNING *
```

It's correct, and for a quiet link it's fine. At 300 a second on one link, two things go wrong:

1. **They queue.** An `UPDATE` locks its row until it commits. Three hundred updates of one row a second take turns, one at a time, and every redirect waits for the ones before it.
2. **They pile up.** Postgres never changes a row in place; each `UPDATE` writes a new copy and leaves the old one for the cleaner (`VACUUM`). 300 copies a second of one row is a lot of rubbish for one number.

The two jobs, finding the address and counting the click, need different fixes. Finding gets a cache. Counting gets written behind.

## Think of it like this
<!-- bite: 1c184777-2298-4680-b5ab-33411d02341f -->

When the December promo starts, Mama doesn't walk to her book for every customer asking "where's the promo?". She writes it on a card and gives one card to each of her three helpers at the counter. They answer from the card. Every half hour, each helper checks the card against the book.

And she doesn't write each sale in the book as it happens. Each helper keeps a tally on a scrap of paper, and every few minutes adds the tally to the book in one line.

**Where the picture stops working.** If a helper drops their scrap of paper, those sales are lost from the book, though the money is in the tin. For counting clicks, losing a second's worth is fine. For money, it would never be; that's why payments went in the ledger, one line at a time.

## Terms used in this lesson
<!-- bite: 17fa9633-e8c1-4614-8b98-d2e3adfc4a4a -->

1. **Local cache**: This is a cache inside one server's own memory. It's the fastest there is, but each server has its own, and they don't know about each other.
2. **Two-level cache**: This is a local cache in front of a shared one (Redis), in front of the database.
3. **LRU (least recently used)**: This is a rule for a full cache: throw out the entry nobody has asked for in the longest time.
4. **Negative caching**: This is caching the answer "not found", so repeated asks for something that doesn't exist don't reach the database.
5. **Write-behind**: This is writing changes to memory first and to the database later, in batches.

## Step 1: a cache in each server
<!-- bite: 8b5f0b8f-e3fc-4402-9868-966f2782a64b -->

Caching 1's `getOrLoad` puts the link in Redis. That takes the load off Postgres, but now Redis gets all 300 requests a second for one key. Redis can take that, but it's a network trip on every click, and with Redis split over several nodes, one key always lives on one node: a hot key is one busy node.

So each server keeps the hottest links in its own memory too. Java spells the LRU directly: `LinkedHashMap` with access-order on does the move-to-end bookkeeping Express hand-rolled, and the eldest-entry hook does the eviction — about twenty lines, all of them the map's own contract:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

public class LocalCache<V> {

    private record Entry<V>(V value, Instant expiresAt) {
    }

    private final int maxSize;
    private final Duration ttl;
    private final Clock clock;
    private final LinkedHashMap<String, Entry<V>> map;

    public LocalCache(int maxSize, Duration ttl, Clock clock) {
        this.maxSize = maxSize;
        this.ttl = ttl;
        this.clock = clock;
        this.map = new LinkedHashMap<>(maxSize, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<String, Entry<V>> eldest) {
                return size() > LocalCache.this.maxSize;
            }
        };
    }

    public synchronized Optional<V> get(String key) {
        Entry<V> entry = map.get(key);          // access order: a get is a use
        if (entry == null) {
            return Optional.empty();
        }
        if (!entry.expiresAt().isAfter(clock.instant())) {
            map.remove(key);
            return Optional.empty();
        }
        return Optional.of(entry.value());
    }

    public synchronized void put(String key, V value) {
        map.put(key, new Entry<>(value, clock.instant().plus(ttl)));
    }

    public synchronized void delete(String key) {
        map.remove(key);
    }
}
```

## Step 1: how the local cache works
<!-- bite: d66437d4-af1a-494f-b630-f629ede4a5b9 -->

Three ideas in a few lines, each the Java spelling of a sibling shape:

1. **Access order is the LRU.** With `accessOrder = true`, every `get` and `put` moves that key to the most-recently-used end, so the head of the map is always the least recently used — exactly the entry `removeEldestEntry` throws out above the size cap. Express deletes-and-reinserts by hand to get the same ordering; Flask needs a lock around a plain dict doing it. Servlet threads here need the lock too (every method is `synchronized` — a `LinkedHashMap` is not thread-safe, and pretending otherwise is a race with a timer on it), but the ordering itself is the map's, free.
2. **A size limit.** 1,000 links at a few hundred bytes each is well under a megabyte. Without a limit, a local cache is a memory leak.
3. **A short TTL.** Each server's copy lives 30 seconds. That's the honest answer to "how stale can it be": when staff disable a link, a server may keep redirecting for up to 30 seconds. For a promo link, that's fine. (The real-time lessons' Redis pub/sub can tell servers at once, later in the course; until then, 30 seconds is the stated price.)

`Clock` is injected — the same bean the planner already uses — so a test moves time forward instead of waiting.

## Step 2: two levels, and "not found"
<!-- bite: cc4ba40b-9772-499e-8fd8-74f81cc3b3fc -->

The service now looks in three places, fastest first. The cached shape is one record — argued aloud against the siblings' union types: Express caches `{url, expiresAt, disabled} | {missing: true}`, and Java could spell that as a sealed interface with two records. One record with a null `url` means missing is less pretty and needs no polymorphic Jackson setup to cross Redis as JSON, which is the whole ballgame for a value that must serialise. `links/CachedLink.java`:

```java
package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;

public record CachedLink(String url, OffsetDateTime expiresAt, boolean disabled) {

    public boolean missing() {
        return url == null;
    }

    public static CachedLink missingLink() {
        return new CachedLink(null, null, false);
    }

    public static CachedLink of(Link link) {
        return new CachedLink(link.url(), link.expiresAt(), link.disabledAt() != null);
    }
}
```

and `LinksService.find` — the local cache is a constructor-built field beside the repository and the shared `Cache` (the clock already arrives by injection from part 1, so the field is `new LocalCache<>(1000, Duration.ofSeconds(30), clock)`, no new dependency):

```java
    private static final com.fasterxml.jackson.core.type.TypeReference<CachedLink> CACHED_TYPE =
            new com.fasterxml.jackson.core.type.TypeReference<>() {
            };
    private static final java.time.Duration LINK_TTL = java.time.Duration.ofHours(1);
    private static final java.time.Duration MISSING_TTL = java.time.Duration.ofSeconds(60);

    CachedLink find(String code) {
        var hit = local.get(code);
        if (hit.isPresent()) {
            return hit.get();
        }
        CachedLink loaded = cache.getOrLoad("link:" + code, CACHED_TYPE,
                value -> value.missing() ? MISSING_TTL : LINK_TTL,
                () -> links.findByCode(code).map(CachedLink::of)
                        .orElseGet(CachedLink::missingLink));
        local.put(code, loaded);
        return loaded;
    }
```

Two choices to notice:

1. **We cache the link, not the answer.** The cache holds the address and its end date; *whether it has ended* is judged fresh on every click (Step 4), against the clock. So a promo ending at 18:00 ends at 18:00, not up to an hour later when the cached copy expires. This is precisely what part 1's `ttlFor` function parameter was for, arrived on schedule.
2. **"Missing" is cached too.** Someone trying codes one after another (`4c93`, `4c94`, ...) would otherwise send every guess to Postgres. Now each code costs one database read, then comes from memory — locally for 30 seconds, in Redis for 60. Short, so a brand-new link isn't hidden for an hour behind an old "not found".

When staff disable a link, the service writes Postgres first, then deletes the copies it owns. The shared `Cache` door gains the one method this needs — `void delete(String key)`, both twins growing with it (`RedisCache`'s version is a logged try/catch around `redis.delete(key)`, the `InMemoryCache`'s a map remove; the interface growing breaks its fakes loudly, as usual):

```java
    public LinkView disable(AuthUser actor, String code) {
        Link link = links.disable(code)
                .orElseThrow(() -> new LinkNotFoundException(code));
        cache.delete("link:" + code);
        local.delete(code);
        return view(link);
    }
```

The other servers' local copies end within 30 seconds, and their Redis copies are already gone, so the first post-expiry read loads the disabled state and re-caches *that* — facts again, judged per click.

## Worked example 1: one minute of the promo, counted at every level
<!-- bite: 6993352b-d4ec-46a8-bdb6-489cb86f3e83 -->

300 redirects a second for 60 seconds, spread evenly over 3 servers. Each server's local cache holds the link for 30 seconds; Redis holds it for an hour.

| Level | Working | Count |
|---|---|---|
| Redirects | 300 × 60 | **18,000** |
| Reach Redis | each server misses locally twice (two 30-second windows): 3 × 2 | **6** |
| Reach Postgres | Redis holds the code for the hour; only the first miss loads | **1** |
| Redis alone (no local) | every click one Redis read on one hot key | 18,000 |

The busiest link in the system is now the cheapest to serve: 6,000 redirects per server answered from its own memory, six Redis reads in the minute, one database read. A disabled-mid-promo variant of the same minute: server A handles the disable and deletes its copies; B and C keep redirecting for at most their remaining local TTL — up to 30 seconds — then load the disabled facts from Redis (deleted, so: from Postgres, once) and answer 410.

## Seeing the hot link
<!-- bite: ebb5e626-e843-49c7-be02-30ce91f2a884 -->

One minute of the promo, and how many requests reach each level.

![Today's promo at 300 redirects a second for a minute: 18000 redirects in all; each of 3 servers keeps the code in its own memory for 30 seconds, so Redis is asked 6 times; Redis keeps it for an hour, so Postgres is asked once; Redis alone would have had all 18000 on one key.](../../../images/sb8-hot-link.svg)

## Step 3: counting clicks behind
<!-- bite: c584c3f5-3e8f-4f7c-8005-218fe2ad71a6 -->

Now the counting. Instead of an `UPDATE` per click, each server adds clicks up in memory and writes them all once a second, in one statement. Per-code counters are `LongAdder`s — Java's contention-friendly counter, the honest spelling of the siblings' locked maps and plain object increments: increments from many servlet threads mostly don't collide, and where they do, `LongAdder` absorbs it better than a synchronized counter on the redirect path. `links/ClickCounter.java`:

```java
package com.mamaput.mamaput.links;

import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.LongAdder;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class ClickCounter {

    private static final Logger LOGGER = System.getLogger(ClickCounter.class.getName());

    private final NamedParameterJdbcTemplate jdbc;
    private volatile ConcurrentHashMap<String, LongAdder> pending = new ConcurrentHashMap<>();

    public ClickCounter(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void count(String code) {
        pending.computeIfAbsent(code, key -> new LongAdder()).increment();
    }

    @Scheduled(fixedDelay = 1000)
    public void flush() {
        ConcurrentHashMap<String, LongAdder> batch;
        synchronized (this) {
            if (pending.isEmpty()) {
                return;
            }
            batch = pending;                                  // clicks during the write go in the new map
            pending = new ConcurrentHashMap<>();
        }
        String[] codes = batch.keySet().toArray(String[]::new);
        long[] counts = batch.values().stream().mapToLong(LongAdder::sum).toArray();
        try {
            jdbc.update(
                    "UPDATE links SET clicks = clicks + x.n "
                            + "FROM unnest(CAST(:codes AS text[]), CAST(:counts AS bigint[])) AS x(code, n) "
                            + "WHERE links.code = x.code",
                    Map.of("codes", codes, "counts", counts));
        } catch (DataAccessException ex) {
            batch.forEach((code, adder) -> pending
                    .computeIfAbsent(code, key -> new LongAdder()).add(adder.sum()));
            LOGGER.log(Level.WARNING, "click flush failed, counts kept for next second: {0}",
                    ex.getMessage());
        }
    }

    @jakarta.annotation.PreDestroy
    public void stop() {
        flush();
    }
}
```

What the counter does, piece by piece:

1. **`unnest` turns two arrays into rows.** `unnest(['4c92','4c93'], [287, 3])` is a little table of two rows, and the `UPDATE ... FROM` adds each count to its link. A thousand different links still make one statement. (Binding two array parameters through the named template is spelled exactly as printed and heads the live-check list; the fallback shape — one update per distinct code in the batch, inside one transaction — is the same flush at coarser grain.)
2. **A fresh map before writing.** Clicks that arrive while the write is happening go into the new map, so none are counted twice or dropped. The `volatile` field is what lets `count` read the current map without taking the lock the swapper holds.
3. **A failed write puts its counts back.** Postgres down for a moment means the counts wait in memory and go next second.
4. **`stop()` flushes, at `@PreDestroy`.** Background Jobs 1's politeness, spent on the counter that lives in the web process: context close runs the flush before the JVM goes. Until then, a hard kill loses up to a second of clicks (next section). Killing the app politely loses none. Note the flush loop rides `@Scheduled` — `@EnableScheduling` has been on since the setup lessons — in the **web** process, where the counts live. A worker copy's counter sits empty and its flush no-ops, said aloud because the siblings' separate-worker shapes make the question natural: pending clicks are per-web-process state, so no worker can flush them for us.

The redirect now calls `clicks.count(code)` and never waits for it. A click costs a map update.

## Worked example 2: what a crash costs, exactly
<!-- bite: 1b4aaede-a060-4a9d-aa68-a18a227453d8 -->

300 clicks a second over 3 servers, each flushing once a second.

| Question | Working | Answer |
|---|---|---|
| Statements a second to Postgres | 1 flush per server per second | **3** (was 300) |
| Clicks per server per second | 300 / 3 | 100 |
| One server crashes, worst case | clicks since its last flush: at most 1 s × 100 | **~100 clicks lost** |
| That server stops politely | `@PreDestroy` flushes first | **0 lost** |

Be exact about the trade, because write-behind always loses something: if a server crashes hard, it loses the clicks it counted since its last flush — at most one second's worth, on that one server. The redirects all happened; only the count is a little low. That's a fine trade for a click count. It would be a terrible one for money, which is why `settle` never batches and the ledger is written in the same transaction as the payment.

## Seeing the clicks written behind
<!-- bite: 7b231c27-3fcb-43ec-aceb-6b72eb6f7815 -->

300 clicks a second, and what reaches Postgres.

![300 clicks a second over 3 servers: each server adds clicks in memory with a LongAdder per code and writes them once a second in one batched update, so Postgres gets 3 statements a second instead of 300; a server that crashes loses at most its last second, about 100 clicks; one stopped politely flushes first and loses none.](../../../images/sb8-click-flush.svg)

## Step 4: the redirect now
<!-- bite: 58de92a7-b3c0-4006-a8f7-a289b020eaf0 -->

With both changes, the service's `follow` becomes the find plus the fresh judgement — the controller from part 1 does not change a line, which is the reward for judging in the service:

```java
    public Follow follow(String code) {
        CachedLink found = find(code);
        if (found.missing()) {
            return new Follow("missing", null);
        }
        clicks.count(code);
        boolean ended = found.disabled()
                || (found.expiresAt() != null
                        && !found.expiresAt().isAfter(java.time.OffsetDateTime.now(clock)));
        return ended ? new Follow("ended", null) : new Follow("ok", found.url());
    }
```

Made-up codes aren't counted (there's no row to add them to). Clicks on an ended link are: someone did open it, and Mama may want to know the flyers are still being read.

One route joins the staff side: `GET /links/{code}/stats`, behind the same `LINKS_WRITE` permission as creating (click counts are staff data, not public vanity metrics), reading `clicks` from Postgres and honestly up to a second behind per server. The route reads the row directly rather than through `find()`, because stats want the stored count, not a cached guess at the destination:

```java
    public LinkView stats(String code) {
        return links.findByCode(code).map(this::view)
                .orElseThrow(() -> new LinkNotFoundException(code));
    }
```

```java
    @GetMapping("/links/{code}/stats")
    @RequiresPermission(Action.LINKS_WRITE)
    public Envelope<LinkView> stats(AuthUser currentUser, @PathVariable String code) {
        return new Envelope<>(linksService.stats(code), null);
    }
```

The pin moves by one operation, derived in the open: **51 + 1 (the stats read) = 52**, permission set 29 → 30 — 15 public + 7 login + 30 permission now, the batch's final derivation. The contract test moves in the same change:

```java
        assertEquals(52, countOperations(document));   // 51 (short links 1) + 1 stats operation
```

If Mama ever wants clicks per hour or per area, that's not a counter's job; each click would become an event to sum, and a separate store would add them up. The counter's whole virtue is that it is *not* that.

## Step 5: testing
<!-- bite: c096303b-710c-45e2-aa95-ae06e78e091a -->

Three tests, none of them slow:

1. **`LocalCache`**, with a fake clock: an entry is there at 29 seconds and gone at 31; with a size of 2, using `a` then adding `c` after touching `a` again throws out `b`, not `a` (access order, asserted through the public `get`/`put` only).
2. **The click counter**, over a `NamedParameterJdbcTemplate` fake that records its SQL and parameters and can be told to fail: 5 clicks on one code and 2 on another make one statement carrying `[5, 2]`; after a failed flush, the next flush carries the same counts again; a `stop()` after counts flushes them.
3. **The route**, through the HTTP tests with `InMemoryCache` (Caching 1's twin): 10 redirects of one code read the repository once; a disabled link answers `410` after its local entry is deleted; an unknown code read twice reaches the repository once (the missing sentinel at work).

## The Java in this lesson
<!-- bite: 4ef71e0b-15b5-4569-a19c-385509bb00e2 -->

1. **`LinkedHashMap` with `accessOrder = true`**: The LRU ordering is a constructor argument, and `removeEldestEntry` is the eviction policy as a two-line override — the structures doing the work they were built for, under a `synchronized` lock the servlet threads still owe it.
2. **`LongAdder` per code in a `ConcurrentHashMap`**: `computeIfAbsent` makes "get or create the counter" one atomic step, so two threads racing a first click on a code share one adder. The redirect path touches nothing but this.
3. **Swap-then-write with a `volatile` map**: The batch is swapped under a lock, written outside it, and `count` reads the volatile reference lock-free — clicks during the write land in the next batch by construction, the siblings' fresh-map trick in Java spelling.
4. **`unnest(CAST(:codes AS text[]), CAST(:counts AS bigint[]))`**: Two bound arrays become the rows of one `UPDATE ... FROM`. The casts are printed because the binder cannot guess element types from empty Java arrays — and labelled for the live list, because binder behaviour across array types is exactly the kind of thing to verify on the pinned line.
5. **`@Scheduled(fixedDelay = 1000)` plus `@PreDestroy`**: The flush loop is the scheduler this subject already runs (Payments and Webhooks 3's sender tick lineage), and the drain is Background Jobs 1's `@PreDestroy` politeness — two lifecycle hooks, one per promise ("written behind", "flushed on the way out").
6. **One record, null means missing**: `CachedLink` crosses Redis as plain JSON with no type tags, at the cost of one `url == null` check — chosen aloud over a sealed union whose Jackson configuration would be a second lesson hiding inside this one.

## Your project so far
<!-- bite: aa3dae8e-8ef6-4c9d-83f6-6e4e2c3bb771 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── LocalCache.java          ← NEW: access-ordered LRU, size cap, TTL, injected Clock
    │   ├── Cache.java               ← + delete(key)
    │   ├── RedisCache.java          ← + delete: logged try/catch around redis.delete
    │   └── InMemoryCache.java       ← + delete: map remove
    └── links/
        ├── CachedLink.java          ← NEW: url/expiresAt/disabled; null url means missing
        ├── LinksService.java        ← find(): local → Redis → Postgres; disable deletes copies;
        │                              follow() counts via ClickCounter, judges ended fresh
        ├── ClickCounter.java        ← NEW: LongAdder counts, one unnest UPDATE a second,
        │                              counts kept on failure, @PreDestroy flush
        └── LinksController.java     ← + GET /links/{code}/stats (pin 52, final)
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: bd309c9e-1ec7-4300-a2f0-16569a12f917 -->

1. **A local cache with no size limit.** It grows until the server runs out of memory. Always cap it — `removeEldestEntry` is the cap, in code.
2. **Caching the decision instead of the facts.** Cache "ok, go to X" and an expired promo keeps working until the cache expires. Cache the link and decide on each click.
3. **Not caching "not found".** Anyone guessing codes then reaches the database on every guess.
4. **An `UPDATE` per click on a hot row.** Every click waits for the one before. Count in memory, write in batches.
5. **Write-behind for things that must not be lost.** Counts can lose a second. Money, orders and anything a customer was promised can't.
6. **Forgetting the flush belongs to the web process.** Pending clicks exist only where redirects were served; a worker-side flush loop would faithfully flush empty maps while the web copy's counts died with it.

## Check your understanding
<!-- bite: a797ebfb-f35b-4ae0-87bf-bea0546ded71 -->

Try each one before you open the answer.

1. <!-- q: open id="92bf039f" -->
   A promo gets 300 redirects a second for 60 seconds, spread over 3 servers. Each server's local cache keeps the link for 30 seconds, and Redis keeps it for an hour. How many redirects are there, how many reach Redis, and how many reach Postgres?

   <details><summary>Answer</summary>

   300 × 60 = 18,000 redirects. Each server asks Redis once per 30-second window, and 60 seconds is 2 windows, so 3 × 2 = 6 reach Redis. Redis keeps it for an hour, so Postgres is asked once.

   </details>

2. <!-- q: mcq id="84dbd099" -->
   Staff disable the promo link. Server A handled the request and deleted its own copies. How long can servers B and C keep redirecting it?

   - [x] Up to 30 seconds, until their local copies expire
   - [ ] Up to an hour, until Redis's copy expires
   - [ ] Not at all; every server stops at once
   - [ ] Until they are restarted

   <details><summary>Answer</summary>

   Up to 30 seconds. The service deleted the Redis copy, so B and C will load the disabled link the next time they go to Redis, which is when their 30-second local copies expire.

   </details>

3. <!-- q: open id="754c2f1a" -->
   300 clicks a second are spread evenly over 3 servers, and each flushes once a second. How many `UPDATE` statements a second reach Postgres, and how many clicks can one server's crash lose at most?

   <details><summary>Answer</summary>

   3 statements a second, one per server, instead of 300. Each server handles 100 clicks a second, so a crash loses at most about 100: the clicks since its last flush.

   </details>

4. <!-- q: mcq id="4bf264bc" -->
   Why does `find` cache `{missing}` for codes that don't exist?

   - [x] So someone trying made-up codes reaches the database once per code, not once per try
   - [ ] So the 404 page loads faster for real customers
   - [ ] Because Redis can't store null
   - [ ] So deleted links come back automatically

   <details><summary>Answer</summary>

   A scanner trying codes, or a bot retrying a typo, would otherwise send every request to Postgres. Caching "not found" (as a `CachedLink` with a null url, 60 seconds in Redis) stops that. Its TTL is kept short so a new link isn't hidden for long.

   </details>

5. <!-- q: mcq id="22da4ae8" -->
   The promo ends at 18:00, and its link was cached at 17:55 for an hour. What happens at 18:01?

   - [x] 410, because the end date is checked on every click
   - [ ] 302 until 18:55, when the cache expires
   - [ ] 404, because the cache is deleted at 18:00
   - [ ] 302, because cached links never end

   <details><summary>Answer</summary>

   410. The cache holds the link's facts, including `expiresAt`, not the decision. Every click compares `expiresAt` with the clock, so the promo ends on time.

   </details>

6. <!-- q: open id="4ec1d05c" -->
   Why must the click flush live in the web process and not in the worker? Answer with the state involved.

   <details><summary>Answer</summary>

   Pending clicks are counts in the web copy's own memory (`LongAdder`s in its `ClickCounter`); the worker never sees a redirect and holds only empty maps. A worker-side loop would flush nothing while the web copy's unflushed second died with it — so `@Scheduled` flushes where the counting happened, and `@PreDestroy` flushes on the way out.

   </details>

## Check your understanding: worked problems
<!-- bite: 82eebcae-caef-484b-b567-a47044ea2333 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="4aae0424" answer="15" -->
   5 servers, one code at 200 redirects a second for 90 seconds, local TTL 30 seconds, Redis TTL an hour. How many times is Redis asked for the code?

   <details><summary>Answer</summary>

   Each server misses locally once per 30-second window: 90 / 30 = 3 windows per server. 5 servers × 3 windows = **15** reads reach Redis. (Postgres is still asked once, on the first miss, because Redis holds the code for the hour.)

   </details>

2. <!-- q: exact id="29615521" answer="3" -->
   900 clicks a second over 3 servers, each flushing once a second. How many batched `UPDATE` statements a second reach Postgres?

   <details><summary>Answer</summary>

   One per server per second: **3** — against 900 single-click updates before write-behind.

   </details>

3. <!-- q: mcq id="cd19bc47" -->
   A counting fake records one flush carrying codes `[4c92, 4c93]` with counts `[287, 3]`. What did the statement do?

   - [x] Added 287 to link `4c92`'s clicks and 3 to `4c93`'s, in one UPDATE
   - [ ] Set `4c92`'s clicks to 287 and `4c93`'s to 3
   - [ ] Deleted the two links' old click rows
   - [ ] Counted 290 new links

   <details><summary>Answer</summary>

   `clicks = clicks + x.n` over the unnested pairs: an increment per row, one statement for the whole batch. Setting would lose every click before the flush; the lesson's SQL adds.

   </details>

4. <!-- q: open id="7453f569" -->
   A flush fails while 40 clicks for the promo code are in the swapped-out batch, and 15 more clicks arrive during the failed write. The next flush succeeds. What lands in Postgres for the promo code, and why none are lost or doubled?

   <details><summary>Answer</summary>

   55. The 15 arrived after the swap, so they sit in the new map; the failure path merges the batch's 40 back into the pending map (adding to whatever accumulated meanwhile), so the next flush carries 40 + 15 = 55 in one increment. Nothing was written on the failed attempt, so nothing doubles.

   </details>

## Practice
<!-- bite: ac0ef3bb-d383-44c3-bdc6-013c92093ef5 -->

1. Add `LocalCache` with its tests, the two-level `find`, and the click counter.
2. Change the redirect path (service only) and confirm the controller didn't need to move.
3. Load-test one code (any load tool you already have; do not follow redirects) for 20 seconds during a busy minute.

**Done when** the tests pass; during the load test Postgres shows about one batched `UPDATE` a second per server instead of one per click; the click count after the test is within a second's worth of the load tool's total; and a disabled link answers `410` from every server within 30 seconds.

## Tradeoffs and limits
<!-- bite: 5aea84a7-2cd8-492d-abcb-83784c35312c -->

- **Local copies diverge for 30 seconds.** Disable and stats are eventually-consistent across servers — stated per layer, bounded by the local TTL, and the first Redis pub/sub lesson is where "at once" becomes available to buy.
- **The click count is a second stale per server, forever.** `GET /links/{code}/stats` reads the stored number; three servers can be up to three flushes behind in total. For a promo tally that's invisible; for anything billed or promised it would be disqualifying, which is why money never takes this path.
- **A hard crash loses a second, a polite stop loses none.** The `@PreDestroy` flush covers deploys and shutdowns; `kill -9` is the honest residue, sized in worked example 2.
- **Negative caching delays new links by up to 60 seconds in Redis** for a code that was guessed before it existed — the accepted cost of scanner-proofing, and the reason the missing TTL is a minute rather than an hour.

## Before moving on
<!-- bite: dd75a519-d6c9-4549-858d-6add9023c70c -->

The busiest link is now the cheapest: answered from each server's own memory, with Postgres asked about once an hour, and its clicks counted with one write a second.

Look at what's still slow, though. The kitchen screen. The cooks still have to *refresh* to see new orders, and in a lunch rush a paid order can sit unseen for a minute. Caching made reads faster. The kitchen doesn't want faster reads; it wants to be **told** the moment something changes.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/050-real-time-1|Real-time Updates 1]]. Polling, SSE and WebSockets compared, and a stream that tells the kitchen the moment an order is paid.

## Related
<!-- bite: fcf92aef-5ec9-4a57-bdf9-b8ef6ebea0e4 -->

- [[backend/09-caching/07-distributed-caching-1/index|Distributed Caching 1]]: local caches and a shared cache across three servers
- [[backend/frameworks/spring-boot/05-what-real-products-need/048-short-links-1|Previous: Short Links 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]] — the shared level this lesson puts the local one in front of

## About this lesson
<!-- bite: df8452f8-a14c-4b98-8b70-d8a64b71dd7d -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|Short Links 2: Hot Links, Click Counts and Many Servers]]. Written from that lesson in Spring idiom (`LinkedHashMap` access-order as the LRU instead of hand-moved map entries, still `synchronized` for servlet threads; one `CachedLink` record with a null url for missing instead of a sealed union, so the value crosses Redis as plain JSON; `LongAdder` counters in a swapped `ConcurrentHashMap` instead of locked plain maps; the flush as `@Scheduled` riding the web process — where the counts live — with `@PreDestroy`'s flush on shutdown, the worker-side alternative argued and refused by where the state is; stats gated by the same `LINKS_WRITE` as creating), against the post-Short-Links-1 state (pin 51 → 52 = 15 public + 7 login + 30 permission, the batch's final pin), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the hot-link counts (18,000 → 6 Redis → 1 Postgres), the flush arithmetic (3 statements a second, ~100 clicks lost per crashed copy) and the LRU eviction order were modelled in the batch diagram script (`scripts/diagrams/spring_batch8.py`, asserted before drawing) — but no Maven resolution, no `@Scheduled` flush firing, no `unnest` array binding through the named template, no `@PreDestroy` ordering against context close and no HTTP answer was observed, there being no Spring jars locally and no network installs; array-parameter binding for `CAST(:codes AS text[])`, `LongAdder.sum()` visibility across the swap, and `removeEldestEntry` invocation timing head this batch's live-check list. Lessons pin `redis:7` and `postgres:17`; the batched `unnest` update and the two-level structures' SQL were exercised verbatim on a labelled scratch `postgres:16-alpine`, and the cache-aside miss/hit shapes on a labelled scratch `redis:7-alpine`.
- **Level:** Intermediate → Advanced. Lesson 49, part 2 of 2 on short links, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers hot keys, a local access-ordered cache in front of Redis, negative caching with a sentinel record, caching facts rather than decisions, click counts written behind with one batched update a second, and exactly what a crash loses — ending this batch with the kitchen asking to be told, not polled.
