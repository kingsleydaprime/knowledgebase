---
id: 36ba4784-3fad-414c-9dc8-389af9d1618b
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

**A cache is a place where you keep a copy of an answer you've already worked out, so the next person who asks the same question gets the copy, quickly, instead of you working it out again.**

## Before you start
<!-- bite: 44bb88fd-35ed-483e-bfc5-c087acefb4cb -->

You should have the menu service and its listing queries from [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Listing 1]], the presenter discipline from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]], and the background jobs from [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs and Queues 2]] — whose queue, note, is a Postgres table. This subject has **no Redis yet**; this lesson starts the first one.

After this lesson you will be able to:

1. Decide what's worth caching, and how stale each thing is allowed to be.
2. Run a Redis set up for cache copies, and say why it can't share settings with stores that must not evict.
3. Write a cache-aside helper that stops stampedes and keeps working when Redis is down, and cache the menu at the right layer.

## What a cache is
<!-- bite: 88356e87-b101-481a-9880-047b36aef778 -->

Hundreds of phones ask for the same menu every minute at lunch, and Mama changes it twice a day. So why ask Postgres every time, and where should a saved copy of the answer live? Mama Put's menu is asked for hundreds of times a minute at lunch, and it changes a few times a day. Asking Postgres every single time is like Mama walking to the market to check prices for every customer, when she could just write them on a board.

This is part 1 of 2. Here we choose what to cache, start the cache Redis, write the helper and cache the menu. Part 2 keeps the cache honest when the menu changes, adds HTTP caching, and shares the rate limits.

## Where we stopped
<!-- bite: aa5cdaa8-006a-4a9f-8066-f9d878733e81 -->

Count the menu requests. Every phone that opens the app asks for the menu list. Each time, Postgres reads the dishes, counts them for `meta.total`, sorts them, and we turn them into JSON and present them. At 12:30, with a few hundred customers looking, that's the same query, with the same answer, hundreds of times a minute.

Postgres can handle it today. But it's work for nothing, it makes every other query (placing orders, which matter more) wait in line behind it, and the day Mama is featured on a food blog, it won't handle it.

## Think of it like this
<!-- bite: 0008a4cb-6428-4cde-becb-aeb9f920b5c5 -->

Ada asks Mama "how much is jollof?". Mama checks her notebook: ₦1,500. Bayo asks the same. Mama checks the notebook again. Then Chidi.

So Mama writes the prices on a board by the counter. Now nobody asks her; they read the board.

But when Mama changes the price of jollof, she must remember to change the board. If she forgets, the board lies.

The board is the cache. Rubbing it out and writing it again is **invalidation**, and forgetting to do that is the bug every cache has at least once.

**Where the picture stops working.** Mama's board shows one thing for everyone. Our cache must be careful when different people should see different answers (staff see more than customers). Copy the wrong person's answer, and Ada sees things only staff should.

## Terms used in caching
<!-- bite: 9628c1c1-3051-4ba8-84c8-ff68e4b14415 -->

1. **Cache hit** and **cache miss**: A hit means the answer was in the cache. A miss means it wasn't, so we work it out and usually store it.
2. **TTL (time to live)**: This is how long a cached copy is kept before Redis deletes it by itself.
3. **Stale**: A cached copy is stale when the real answer has changed but the copy hasn't.
4. **Cache-aside**: This is the most common way to cache: look in the cache; on a miss, read the database, store the result in the cache, return it. The app manages the cache; the database doesn't know it exists.
5. **Stampede**: This is when a popular cached copy expires and many requests miss at the same moment, all running the same expensive query together.
6. **Eviction**: This is Redis deleting keys to make room when its memory is full.
7. **Fail open**: This means the app keeps working, slower, when the cache is unavailable, instead of failing with it.

## Step 1: what to cache, and how stale is OK
<!-- bite: 358fd19e-73fe-4391-82a9-fbac4aebb9c2 -->

A cache is a deliberate lie: "this is the answer", when really it's "this *was* the answer a few seconds ago". So the question for each thing is: **how old an answer can we live with?**

| Data | Read often? | Changes | Can be stale for | Cache? |
|---|---|---|---|---|
| Dish names, prices, photos | Very | A few times a day | Seconds, if edits clear it | Yes |
| `portionsLeft` | Very | Every order | ~10 seconds | Yes, with a short TTL |
| One customer's orders | A little | Often | Not at all | No |
| An order's payment status | Sometimes | Once | Not at all | No |
| The OpenAPI spec | Rarely | Every deploy | Until the next deploy | In memory, not Redis |

The tricky one is `portionsLeft`. It changes every time someone orders. If the cache says "3 left" when really there's 1, is that dangerous?

No, and the reason is important. **The cache can show an old number; the order can't use one.** Placing an order runs the conditional `UPDATE ... WHERE portions_left >= ?` on the real database (Data with PostgreSQL 3's guarded update). If the cached menu said 3 and there's really 1, Ada's order for 2 is refused correctly, with "not enough portions". The cache is for *looking*, the database is for *deciding*. Never let a cached value make a decision that matters, like "is this allowed" or "is there enough".

So: cache the menu, with a short TTL (10 seconds), and clear it straight away when staff edit a dish (part 2's generations make "clear" precise; this lesson already keys by generation and bumps on writes, because a cache that lies for ten seconds after every edit would be caught by lunch). Orders aren't cached at all.

## Step 2: a Redis for cache copies
<!-- bite: 314e31fe-b0e2-4f32-97b3-1d0847ec299a -->

This subject is unusual among the siblings: its jobs queue is Postgres, so no Redis is running yet and nothing here is a *second* Redis beside a queue one. The rule the siblings teach still shapes the start: **keep things you can't lose apart from things you can.** Tomorrow's rate-limit counters must never be evicted (part 2 starts that store, with the opposite policy). A cache, by contrast, *should* throw away the least-used copies when full; they can always be worked out again. One Redis server has one eviction policy, so this first one is born as the cache's:

```bash
docker run -d --name mama-put-cache -p 6380:6379 redis:7 \
  redis-server --maxmemory 128mb --maxmemory-policy allkeys-lru --save ""
```

1. **`--maxmemory 128mb`**: never use more than this.
2. **`--maxmemory-policy allkeys-lru`**: when full, delete the **l**east **r**ecently **u**sed keys.
3. **`--save ""`**: don't write to disk. If the cache restarts empty, that's fine; it fills up again in a few seconds.

The dependency is Boot-managed, so no version line of ours to pin — the same supply-chain posture as the web starter:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-data-redis</artifactId>
</dependency>
```

In `application.properties`, beside the other `mama.put.*` lines (the environment spelling rides along in the nested placeholder, this subject's existing habit for the JWT secret):

```properties
mama.put.cache-redis-url=${CACHE_REDIS_URL:redis://localhost:6380}
```

And the client beans, in `shared/CacheConfig.java`. Two spellings are decided aloud here because part 2 needs both:

1. **Explicit `LettuceConnectionFactory` beans, not Boot's auto-configuration.** Boot's `spring.data.redis.url` configures exactly one Redis. This subject will have two (cache copies, and limits that must not evict), and two named factories with `@Qualifier` injection say which is which at every use site. The cost — writing the factory ourselves — is three lines, printed below.
2. **A 200 ms command timeout on the factory.** A cache that's slow is worse than no cache: a struggling Redis must cost a request at most 200 ms before the fail-open path in Step 3 takes over. (Whether the pinned line takes the timeout in `ClientOptions` exactly as printed here heads this batch's live-check list.)

```java
package com.mamaput.mamaput.shared;

import io.lettuce.core.ClientOptions;
import io.lettuce.core.RedisURI;
import io.lettuce.core.TimeoutOptions;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;

@Configuration
public class CacheConfig {

    @Bean
    LettuceConnectionFactory cacheConnectionFactory(
            @Value("${mama.put.cache-redis-url:redis://localhost:6380}") String url) {
        LettuceConnectionFactory factory = new LettuceConnectionFactory(RedisURI.create(url));
        factory.setClientOptions(ClientOptions.builder()
                .timeoutOptions(TimeoutOptions.enabled(Duration.ofMillis(200)))
                .build());
        return factory;
    }

    @Bean("cacheRedisTemplate")
    StringRedisTemplate cacheRedisTemplate(LettuceConnectionFactory cacheConnectionFactory) {
        return new StringRedisTemplate(cacheConnectionFactory);
    }
}
```

Note what is *not* here: no connection is opened at start-up. Lettuce connects lazily on first command, so on a laptop with no cache container running, the app still boots — and every cache operation then fails open (Step 3), which is exactly the behaviour the tests rely on.

## Step 3: a cache-aside helper
<!-- bite: 9b73fec0-df08-4c7f-9a33-0b3e62028206 -->

`shared/Cache.java`. Java shapes the siblings' helper in two places worth naming: the value type rides a Jackson `TypeReference` (because of type erasure — a `Class<Page>` would hand back maps where dishes should be), and the TTL is a function of the loaded value (because part 2's links cache "not found" for a minute and real links for an hour through the same door):

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.core.type.TypeReference;
import java.time.Duration;
import java.util.function.Function;
import java.util.function.Supplier;

public interface Cache {

    <T> T getOrLoad(String key, TypeReference<T> type,
                    Function<? super T, Duration> ttlFor, Supplier<T> loader);

    long generation(String namespace);

    void bump(String namespace);
}
```

`shared/RedisCache.java`:

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.time.Duration;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ThreadLocalRandom;
import java.util.function.Function;
import java.util.function.Supplier;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

@Component
public class RedisCache implements Cache {

    private static final Logger LOGGER = System.getLogger(RedisCache.class.getName());

    private final StringRedisTemplate redis;
    private final ObjectMapper objectMapper;
    private final ConcurrentHashMap<String, CompletableFuture<?>> inFlight =
            new ConcurrentHashMap<>();

    public RedisCache(@Qualifier("cacheRedisTemplate") StringRedisTemplate redis,
                      ObjectMapper objectMapper) {
        this.redis = redis;
        this.objectMapper = objectMapper;
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T> T getOrLoad(String key, TypeReference<T> type,
                           Function<? super T, Duration> ttlFor, Supplier<T> loader) {
        String hit = read(key);
        if (hit != null) {
            try {
                return objectMapper.readValue(hit, type);
            } catch (JsonProcessingException ex) {
                LOGGER.log(Level.WARNING, "cache entry unreadable for {0}: {1}",
                        key, ex.getMessage());
            }
        }
        CompletableFuture<T> created = new CompletableFuture<>();
        CompletableFuture<?> existing = inFlight.putIfAbsent(key, created);
        if (existing != null) {
            return (T) existing.join();
        }
        try {
            T value = loader.get();
            if (value != null) {
                write(key, value, ttlFor.apply(value));
            }
            created.complete(value);
            return value;
        } catch (RuntimeException ex) {
            created.completeExceptionally(ex);
            throw ex;
        } finally {
            inFlight.remove(key, created);
        }
    }

    @Override
    public long generation(String namespace) {
        String raw = read("gen:" + namespace);
        if (raw == null) {
            return 0;
        }
        try {
            return Long.parseLong(raw);
        } catch (NumberFormatException ex) {
            return 0;
        }
    }

    @Override
    public void bump(String namespace) {
        try {
            redis.opsForValue().increment("gen:" + namespace);
        } catch (DataAccessException ex) {
            LOGGER.log(Level.WARNING,
                    "cache bump FAILED for {0}, stale data possible until TTL: {1}",
                    namespace, ex.getMessage());
        }
    }

    private String read(String key) {
        try {
            return redis.opsForValue().get(key);
        } catch (DataAccessException ex) {
            LOGGER.log(Level.WARNING, "cache read failed, using the database: {0} ({1})",
                    key, ex.getMessage());
            return null;
        }
    }

    private void write(String key, Object value, Duration ttl) {
        String json;
        try {
            json = objectMapper.writeValueAsString(value);
        } catch (JsonProcessingException ex) {
            LOGGER.log(Level.WARNING, "cache write skipped for {0}: {1}", key, ex.getMessage());
            return;
        }
        long jitterSeconds = ThreadLocalRandom.current().nextInt((int) (ttl.toSeconds() / 10) + 1);
        try {
            redis.opsForValue().set(key, json, ttl.plusSeconds(jitterSeconds));
        } catch (DataAccessException ex) {
            LOGGER.log(Level.WARNING, "cache write failed for {0}: {1}", key, ex.getMessage());
        }
    }
}
```

Three protections are built in, each for a real failure.

**1. Redis down means slower, not broken.** A failed read logs and returns `null`, which counts as a miss, so we go to Postgres. A failed write is logged and ignored. The 200 ms command timeout bounds the cost. A cache must **fail open**: the app works without it, just slower. (Compare the queue thinking from Background Jobs: a lost job is lost work, so the queue must *not* fail open. The cache failing open is correct precisely because its contents are copies.)

**2. A stampede becomes one query per server.** Picture 12:30. The menu's copy expires. In the next 50 milliseconds, 200 requests miss. Without care, that's 200 identical queries hitting Postgres at once, at its busiest moment. `inFlight` is a map of "loads in progress": the first request creates the future and loads; the next 199 find it and `join()` the same answer. One query per server instead of 200 — with three servers, at most three queries, which is fine. Two honest edges: waiters receive the loader's exception wrapped in a `CompletionException` by `join`, where the first caller sees it typed (the dish-missing path in Step 4 is careful about exactly this); and a `null` load is never written (there is nothing to store, and a cached null would need its own sentinel — part 2's short links are that sentinel's lesson).

**3. Jitter spreads out expiry.** If you cache 50 things at the same moment with the same TTL, they all expire at the same moment too, and you get 50 misses together. A random extra 0 to a tenth of the TTL, `jitterSeconds`, spreads them out: the 10-second menu copy actually lives 10 or 11 seconds, chosen per write.

The twin for tests, `shared/InMemoryCache.java` — same interface, a `ConcurrentHashMap` of values with expiry instants from the injected `Clock`, a synchronized load so the twin's stampede test also sees one load, and generations in a second map. Its honesty limit is stated once: it stores objects, not JSON, so it cannot catch a serialisation bug. The Redis twin of the test is the closed-port walk in part 2.

## Worked example 1: the stampede, counted
<!-- bite: d8281b4d-d823-42bd-b5cd-2f5a516dc43d -->

The menu copy expires at 12:30:00. In the following moment, 300 requests arrive across 3 web copies (100 each), all missing the same key.

| Moment | Caller | What happens | Database loads |
|---|---|---|---|
| 12:30:00.000 | copy A, request 1 | miss, creates the future, loads | 1 running |
| 12:30:00.010 | copy A, requests 2–100 | `inFlight` hit, `join()` | waiting |
| 12:30:00.020 | copy B, request 1 | miss in *its* process, loads | 2 running |
| 12:30:00.030 | copy C, request 1 | miss in *its* process, loads | 3 running |
| 12:30:00.060 | all three loaders finish | each writes its copy (`SET` with 10 s + jitter), completes its future | 3 done |

Counts: 300 requests, **3** Postgres queries, 297 answered by waiting behind their own server's single load. Without single-flight the same moment is 300 queries — the stampede the map exists to prevent. The jitter then spreads the *next* expiry: each copy expires at its own write time plus 10 or 11 seconds, not all three at the same tick.

## Seeing cache-aside
<!-- bite: ddc61fa3-c071-43d5-8e06-553bc82c7468 -->

The helper from this step as a picture, including the day Redis goes down.

![Cache-aside for the menu: menuService.list asks cache.getOrLoad with a 10-second TTL; a hit returns the copy in about a millisecond; on a miss one load per server reads Postgres while the others wait for it, then stores the answer with SET EX 10 plus jitter; if the cache Redis is down, after a 200 ms timeout the read falls through to Postgres.](../../../images/sb8-cache-aside.svg)

## Step 4: cache at the right layer
<!-- bite: 46fef2d9-84ab-4877-ab03-f729e7b40a36 -->

Where does the cache go? Not around the whole HTTP response. Remember who sees what: staff see `portionsLeft` and internal fields customers don't (Authorization 2), field selection (`fields=`, Listing 1) picks after the fact, and the presenters differ by viewer. Cache whole responses, and one day a staff member's response lands in the cache and every customer sees it.

So we cache the **data**, in the menu service, and let the presenters run *after* the cache, on every request:

```text
request → route → presenter ← menu service → cache → repository → Postgres
                                            ↑ cached here: the same rows for everyone
```

In `menu/MenuService.java` — the class already named in Listing 1's pass-through — the two reads gain the cache, each keyed by generation (part 2 explains generations in full) plus a hash of the *validated* query. The hash input deserves its sentence: Express hashes the query's JSON. Java's honest equivalent is the record's own `toString` — `ListMenuQuery` is a record whose components render in declaration order, so equal queries render equally, unequal ones (virtually always) differently, and no JSON spelling needs inventing. The 16 hex characters kept are 64 bits of the digest, more than enough to tell queries apart.

```java
    private static final java.time.Duration MENU_TTL = java.time.Duration.ofSeconds(10);
    private static final com.fasterxml.jackson.core.type.TypeReference<Page<Dish>> PAGE_TYPE =
            new com.fasterxml.jackson.core.type.TypeReference<>() {
            };
    private static final com.fasterxml.jackson.core.type.TypeReference<Dish> DISH_TYPE =
            new com.fasterxml.jackson.core.type.TypeReference<>() {
            };

    private String menuKey(String suffix) {
        return "menu:" + cache.generation("menu") + suffix;
    }

    public Page<Dish> list(ListMenuQuery query) {
        String hash = sha256Hex(query.toString()).substring(0, 16);
        return cache.getOrLoad(menuKey(":list:" + hash), PAGE_TYPE,
                page -> MENU_TTL, () -> menuRepository.list(query));
    }

    public Dish getOrThrow(long dishId) {
        Dish dish = cache.getOrLoad(menuKey(":dish:" + dishId), DISH_TYPE,
                ignored -> MENU_TTL,
                () -> menuRepository.findById(dishId).orElse(null));
        if (dish == null) {
            throw new DishNotFoundException(dishId);
        }
        return dish;
    }

    private static String sha256Hex(String text) {
        try {
            byte[] digest = java.security.MessageDigest.getInstance("SHA-256")
                    .digest(text.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            return java.util.HexFormat.of().formatHex(digest);
        } catch (java.security.NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 unavailable", ex);
        }
    }
```

`MenuService`'s constructor gains the `Cache` door (`RedisCache` in the web and worker compositions, `InMemoryCache` in tests — handed constructions in tests gain the argument in this same change, an `InMemoryCache` wherever a test touches `list` or `getOrThrow`). Three details:

1. **The loader may return null, and nothing is stored for it.** A missing dish loads as null, `getOrThrow` throws `DishNotFoundException` exactly as before, and repeated misses for a nonexistent dish reach the repository each time. Negative caching is a real technique (short links in part 2 cache "not found" deliberately, with a sentinel record); for dishes, a missing id is an exceptional path, not a hot one.
2. **Never build cache keys from raw, unvalidated input.** `query` here has already passed through `ListMenuQuery.of`'s allow-lists (Listing 1). An attacker sending a million random query strings against a raw key would fill the cache with a million useless keys and push out the useful ones; against a validated record the shapes are finite.
3. **The writes bump, after the write.** `add`, `change`, `remove` and `setPhoto` each gain one line after their repository call — write first, then `cache.bump("menu")`, whose ordering part 2 argues in full — and the photo worker's processor gains the same line after `setProcessedPhoto`, because a processed photo is a menu change that happens in another process (`Processors` gains the `Cache` door appended, hand constructions updated):

```java
    public Dish add(NewDish input) {
        Dish dish = menuRepository.create(input.name(), input.priceNaira());
        cache.bump("menu");
        return dish;
    }
```

What isn't cached: anything answer-shaped. `fields=` selection still runs in the controller's `pick` after the cache (Listing 1), presenter differences still run per request, and nothing about *who* is asking goes in the key — because nothing about who is asking comes out of the repository. If a query ever depended on the actor, it would either include the user id in the key or, better, not be cached in this shared way at all.

This lesson adds no routes and no migration — there is no table to add — so the pin stays at **47**, derived in Payments and Webhooks 5.

## The Java in this lesson
<!-- bite: 57f135be-3f00-444c-b647-67e8789fa19a -->

1. **`TypeReference<T>` on the cache door**: The generic type the caller means survives erasure by riding the anonymous subclass's superclass token — the reason `getOrLoad` asks for a `TypeReference<Page<Dish>>` instead of a `Class`. This subject's controllers already bind nested records; this is the same trick pointed at a cache.
2. **`ConcurrentHashMap.putIfAbsent` returning the winner**: The single-flight election is one atomic call — whoever's future lands first loads, everyone else joins theirs. No lock held across the database query, so unrelated keys never wait on each other.
3. **`HexFormat.of().formatHex(digest)`**: The JDK's own hex spelling (Java 17+), no hand-rolled nibble loop — and `MessageDigest`'s checked `NoSuchAlgorithmException` converted once, at the boundary, to the illegal-state every caller already understands.
4. **`Duration.plusSeconds(jitter)` on the `set` overload**: `opsForValue().set(key, json, ttl)` writes the key and its expiry in one command, so a cached copy can never exist without one — the `SET ... EX` the siblings spell by hand.
5. **`@Qualifier("cacheRedisTemplate")`**: Named injection, printed now because part 2 adds a second template bean and an unqualified by-type parameter would go ambiguous in that same change. Saying which Redis at the seam is this subject's version of the siblings' separate client variables.
6. **`catch (DataAccessException)` around every Redis command**: Spring Data Redis's one supertype for "the store couldn't answer", so fail-open catches the connection family's failures without swallowing our own bugs (a serialisation failure is caught separately, beside it, and logged as what it is).

## Your project so far
<!-- bite: 650927e9-6d78-4f04-a9fb-05ea4688cb9c -->

```text
mama-put/
├── pom.xml                                  ← + spring-boot-starter-data-redis (Boot-managed)
├── src/main/resources/application.properties ← + mama.put.cache-redis-url (env-overridable)
└── src/main/java/com/mamaput/mamaput/
    └── shared/
    │   ├── CacheConfig.java             ← NEW: Lettuce factory + cacheRedisTemplate bean
    │   ├── Cache.java                   ← NEW: getOrLoad / generation / bump
    │   ├── RedisCache.java              ← NEW: fail-open, single-flight, jittered TTL
    │   └── InMemoryCache.java           ← NEW: the test twin (objects, not JSON — stated)
    ├── menu/
    │   └── MenuService.java             ← list/getOrThrow cached below the presenter; writes bump
    └── jobs/
        └── Processors.java              ← processPhoto bumps "menu" after the photo lands
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 03830f4e-b0cd-4e0a-9d78-437682850dde -->

1. **Caching whole responses that depend on who's asking.** Staff data reaches customers. Cache the shared data and present it per request.
2. **Letting a cached value make a decision.** "Cache says 3 portions, so allow it." The database decides; the cache only shows.
3. **No TTL.** If one invalidation is ever missed, the data is wrong forever.
4. **A cache that breaks the app when it's down.** Short timeouts, catch the access exception, fall through to the database — fail open, always, for copies.
5. **Cache and counters in one Redis.** One eviction policy can't suit both: copies may evict, counters must not (part 2 starts the second store).
6. **Cache keys from raw input.** Validate first, or attackers fill your cache with junk shaped like your keys.

## Check your understanding
<!-- bite: 82deb3e9-ea7c-4ba0-97db-1ce5e7ae9bff -->

Try each one before you open the answer.

1. <!-- q: open id="3903a44a" -->
   The cache says jollof has 2 portions left; really it has 0. Ada orders 1. What happens, and why is it safe?

   <details><summary>Answer</summary>

   She sees "2 left" and orders, and the conditional `UPDATE` on the real `portions_left` finds 0 and updates nothing, so she gets `not-enough-portions`. The cache only affected what she *saw*, never what was *allowed*.

   </details>

2. <!-- q: mcq id="f05282be" -->
   Why does the cache get its own Redis, separate from the store part 2 will start for rate-limit counters?

   - [x] The cache should evict old copies when full (`allkeys-lru`); counters must never be evicted
   - [ ] Redis can only hold one kind of data
   - [ ] The cache needs more security
   - [ ] Two Redis servers are faster than one

   <details><summary>Answer</summary>

   A cache that's full should throw away its least-used copies — they can be re-made. A counter evicted to make room hands an attacker a fresh set of guesses. One Redis server has one eviction policy, so the two kinds of data live in two servers.

   </details>

3. <!-- q: exact id="067ad72f" answer="3" -->
   300 requests miss the menu key at the same moment, spread evenly over 3 servers. With single-flight `inFlight` maps, at most how many Postgres queries run?

   <details><summary>Answer</summary>

   At most **3**: one per server. The other 297 wait for their server's single load.

   </details>

4. <!-- q: open id="00123a86" -->
   The cache Redis goes down at 12:30. What do customers notice?

   <details><summary>Answer</summary>

   Almost nothing, maybe slightly slower menus. Reads fail within the 200 ms command timeout and fall through to Postgres; writes are ignored. Postgres gets busier — worth an alert, not an outage.

   </details>

5. <!-- q: mcq id="956dba7b" -->
   Why cache the dishes *below* the presenter, not the whole HTTP response?

   - [x] Different viewers and field selections see the same dishes differently, so only the shared data is safe to share
   - [ ] Responses are too big for Redis
   - [ ] Spring MVC can't cache responses
   - [ ] It makes the TTL longer

   <details><summary>Answer</summary>

   Staff see fields customers don't, and `fields=` picking happens per request. Cache the shared rows, and present them per request.

   </details>

6. <!-- q: open id="5b9430dd" -->
   Why does `getOrLoad` take a `TypeReference<T>` instead of a `Class<T>`?

   <details><summary>Answer</summary>

   Generics erase at runtime: `Class<Page>` cannot say the page's items are `Dish`, so Jackson would hand back maps. The anonymous `TypeReference<Page<Dish>>` subclass carries the full type in its superclass, which is what `readValue` binds against.

   </details>

## Check your understanding: worked problems
<!-- bite: 30ec0787-c10a-415e-986b-31704f6faf9b -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="7ba99bb0" answer="3" -->
   The menu copies on all 3 servers are warm. In one minute they each expire once, and 600 requests arrive evenly spread. How many Postgres menu queries run in that minute, at most?

   <details><summary>Answer</summary>

   One load per server per expiry — the first miss after each copy expires loads once, single-flight holds the rest. Three servers, one expiry each: **3**. Loads scale with servers and expiries, not with requests: 600 requests, 3 queries.

   </details>

2. <!-- q: exact id="66f2af3a" answer="11" -->
   A copy is written with a 10-second TTL. Jitter draws between 0 and a tenth of the TTL inclusive. What is the longest, in whole seconds, that this copy can live?

   <details><summary>Answer</summary>

   Jitter is drawn from 0 to $\lfloor 10 / 10 \rfloor = 1$ second, so the expiry is 10 + 1 = **11** seconds at most.

   </details>

3. <!-- q: mcq id="953de35a" -->
   A dish id that doesn't exist is requested twice in a second. How many times does the repository run?

   - [x] Twice: a null load is never stored, so both requests miss and load
   - [ ] Once: the miss is cached like a hit
   - [ ] Never: the cache answers the 404
   - [ ] Once per server, then the controller remembers

   <details><summary>Answer</summary>

   `getOrThrow`'s loader returns null for a missing dish, `RedisCache` writes nothing for null, and both requests load and throw `DishNotFoundException`. Caching "not found" needs a sentinel value, which is short links' Step 2, not the menu's.

   </details>

4. <!-- q: exact id="29ec1f8d" answer="6" -->
   A 60-second TTL gains jitter drawn from 0 up to a tenth of 60, whole seconds. What is the widest spread, in seconds, between two copies written at the same moment — the earliest expiry minus the latest expiry, negated as latest minus earliest?

   <details><summary>Answer</summary>

   Jitter ranges over 0 to $\lfloor 60 / 10 \rfloor = 6$ seconds. Two copies written together expire 60 seconds later and up to 60 + 6 seconds later, so the spread between them is at most **6** seconds — the earliest copy serves stale-free answers for 6 seconds while the latest still holds its copy.

   </details>

## Practice
<!-- bite: 1cbc0aa6-3fdb-4efc-acd0-a9401466a429 -->

1. Write `InMemoryCache`'s behaviour into the HTTP tests: the same test app, running with the memory cache instead of Redis, answers the menu identically (Testing 2's both-profiles habit, pointed at a third store).
2. Run the menu list 50 times in a row with Postgres statement logging on, and count the menu queries.

**Done when** the menu query appears in the Postgres log at most once every 10 seconds per server (3 servers, at most 3 queries after a cold start), stopping the cache container (`docker stop mama-put-cache`) leaves the menu working, and a stampede test — 20 concurrent `list` calls against a counting repository fake — records exactly one load per cache instance.

## Tradeoffs and limits
<!-- bite: 37fb850a-d573-433e-af5a-e5b84d4e91a1 -->

- **Per-process single-flight is not global single-flight.** Three servers can each load once — argued acceptable in Step 3. A shared lock in Redis would make it exactly one, at the price of a lock to get wrong; the revisit trigger is a menu query expensive enough that 3 loads hurt.
- **The in-memory twin stores objects, not JSON.** It cannot catch a wrong `TypeReference` or an unserialisable value. The Redis-backed walk (and part 2's closed-port test) carries that weight; the twin carries the logic.
- **Jitter only spreads whole seconds.** A 10-second TTL gains 0 or 1 second. For sub-second TTLs the formula degenerates to the `+1` floor — still uniform, still honest, just coarser.
- **Fail-open hides a dying cache behind slower menus.** Correct for uptime; the warning log is the signal, and it must be watched, or the cache can be dead for weeks and nobody knows until Postgres falls over.

## Before moving on
<!-- bite: 7d2ae4a2-cdc9-4c90-ac9e-8ffb98241361 -->

The menu now comes from Redis in about a millisecond, doesn't stampede at lunch, and survives the cache dying.

But when Mama changes the price of jollof, customers still see the old price for up to 10 seconds — the bump helps only when it fires between edits in the app process, and the phones still ask for the menu every time they open the app.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]. Generations that make an edit show at once, `Cache-Control` and `ETag` so phones don't even ask, and rate limits shared between servers — with Security 1's Bucket4j trigger finally landing.

## Related
<!-- bite: 5589ced1-dde8-4c45-b911-28207f1888c4 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/045-payments-and-webhooks-5|Previous: Payments and Webhooks 5]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs and Queues 2]] — the Postgres queue this subject runs instead of a Redis one
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Listing 1]] — the validated queries whose shapes become cache keys

## About this lesson
<!-- bite: bb4f0ee8-d66b-4ff1-91ad-0ce995a18933 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1: Cache-Aside, at the Right Layer]]. Written from that lesson in Spring idiom (explicit named `LettuceConnectionFactory`/`StringRedisTemplate` beans instead of Boot's single-server auto-configuration, because part 2 needs a second store; `TypeReference<T>` carrying the erased generic and a `ttlFor` function of the loaded value instead of the siblings' one-TTL JSON helper; single-flight as a `ConcurrentHashMap` of `CompletableFuture`s with `putIfAbsent` election; keys hashed from the validated record's `toString` instead of JSON; caching below the presenter in `MenuService`, bumps after each write including the photo worker's; this subject's first Redis, its queue being Postgres), against the post-Payments-5 state (pin 47, unchanged — caching adds no operations), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the stampede count (300 misses → 3 loads), the jitter band (10 s → 10–11 s) and the 64-bit key hash prefix were modelled in the batch diagram script (`scripts/diagrams/spring_batch8.py`, asserted before drawing) — but no Maven resolution, no Lettuce connection, no command-timeout behaviour, no Jackson binding of `Page<Dish>` through the cache and no HTTP answer was observed, there being no Spring jars locally and no network installs; `ClientOptions` timeout spelling, `opsForValue().set(key, json, Duration)` binding, `increment` on a missing generation key and lazy connection at first command head this batch's live-check list. Lessons pin `redis:7`; the cache store was modelled and its `SET`/`INCR` shapes exercised on a labelled scratch `redis:7-alpine`, nothing pulled.
- **Level:** Advanced. Lesson 46, part 1 of 2 on caching, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what to cache and how stale is fine, a first Redis for copies with `allkeys-lru`, a cache-aside helper that fails open with single-flight loads and TTL jitter, and caching below the presenter.
