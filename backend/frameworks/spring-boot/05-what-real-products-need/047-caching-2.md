---
id: d8b0d76a-f627-46a0-9ab0-df5f0607206a
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

**Invalidation is making sure a cached copy stops being used once the real data has changed.**

## Before you start
<!-- bite: 329ebe34-9200-4bed-be04-52096bd981ba -->

You should have the cache Redis and `Cache.getOrLoad` from [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]], the hand-rolled `TokenBucket` and its per-process limiters from [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]] — including the written Bucket4j revisit trigger that this lesson lands — and the filter ordering from that same lesson.

After this lesson you will be able to:

1. Keep the cache honest when the menu changes, with generation numbers.
2. Use HTTP caching (`Cache-Control`, `ETag`) so phones don't even ask, and keep personal answers out of shared caches.
3. Move the rate limits into a shared Redis store, so every server shares them, and test the cache.

## What invalidation is
<!-- bite: 84b4b74b-f31b-4590-b0e6-a1c59871e94b -->

The menu is cached, but a price change takes up to 10 seconds to show, and phones still ask every time. So how do we make an edit show at once, and how do phones avoid asking at all? It's the hard half of caching: storing a copy is easy, knowing when it's wrong is not.

This is part 2 of 2. We invalidate with generations, add HTTP caching, share the rate limits, and test it all.

## Where we stopped
<!-- bite: 8012bd9d-39ee-4889-b0f7-029d2902f5dd -->

Part 1 caches the menu for 10 seconds, bumps the generation after menu writes, and fails open when Redis is down. But the bump's ordering and limits were only sketched there, every phone still sends a full request each time, and the rate limits still live in each server's memory — Security 1's stated weakness, with its written revisit trigger attached.

## Terms used in this lesson
<!-- bite: 04194ea6-7e13-4872-af94-0502687ec8a8 -->

1. **Invalidation**: This is removing or replacing a cached copy because the real data changed.
2. **Generation**: This is a counter in Redis (`gen:menu`). Every menu key starts with the current generation, so bumping it makes every old key unreachable without finding or deleting anything.
3. **HTTP caching**: This is caching done by the client or a proxy, guided by headers like `Cache-Control` and `ETag`, so some requests never reach us at all.
4. **ETag**: This is a fingerprint of a response body. A client sends it back in `If-None-Match`, and if the body hasn't changed the server answers `304 Not Modified` with no body.
5. **Fixed window**: This is a rate limit counted inside clock-aligned windows (the minute, the hour), resetting all at once at the boundary. Continuous refill — Security 1's bucket — never resets all at once.

## Step 1: keeping it honest, with generations
<!-- bite: bba640bd-a9e6-4109-bfc4-c4eb19fa7f17 -->

Now the hard part, the one in the famous joke ("there are only two hard things in computer science: cache invalidation and naming things").

When Mama changes the price of jollof, which keys must go? `menu:…:dish:1`, obviously. But also *every* list that contains jollof: page 1, page 1 sorted by price, the search for "rice", the filter for "under ₦2,000"... We don't know which of those exist, and searching Redis for them (`KEYS menu:*`) is slow and blocks Redis for everyone while it runs.

So we don't find them. We make them unreachable. Every menu key starts with a **generation number**: `menu:7:list:...`. When anything on the menu changes, `bump("menu")` adds one to the generation (`INCR gen:menu` — one Redis command, atomic server-side). Now every request builds keys starting `menu:8:`, which don't exist yet, so they miss and load fresh data. The old `menu:7:` keys are never read again, and quietly expire within 10 seconds (or get evicted, because nobody uses them).

One `INCR`, and the whole menu cache is new. It costs one extra tiny Redis read per request (the generation), which is worth it.

The order of things in a write matters: **write to the database first, then bump** (part 1 printed the bump lines; this is their argument). Bump first, and a request in between could load the *old* data under the *new* generation and keep it for 10 seconds.

And what if the bump fails, because the cache Redis is down at that moment? `RedisCache.bump` logs it loudly and the old data stays until its TTL runs out: at most 10 seconds of stale menu. That's why the TTL exists even though we invalidate: it's the backstop that limits how wrong the cache can ever be. **Always set a TTL**, even on things you invalidate by hand.

Placing an order changes `portionsLeft` but doesn't bump the generation. That's part 1's choice: at lunch, bumping on every order would empty the cache every few seconds, and the cache would do nothing. Ten seconds of slightly old portion counts is the price, and the conditional `UPDATE` makes it safe to pay.

Background Jobs' photo worker sets processed photos, so it bumps too (part 1 wired it). The worker builds the cache the same way, from the same `CACHE_REDIS_URL` — one more reason the cache client is a bean, not a composition-root local: two processes, one definition.

## Worked example 1: one price change, from write to next read
<!-- bite: 882c887b-7caa-4bc1-9a10-bf8e05946719 -->

Generation `gen:menu` stands at 7. A customer reads the menu; a moment later Mama edits jollof's price; the next customer reads again.

| Step | Working | Result |
|---|---|---|
| Read 1 | key `menu:7:list:<hash>` exists | cached copy, old price, no query |
| Edit | repository `UPDATE` commits, then `bump("menu")` | `gen:menu` 7 → **8** |
| Read 2 | key `menu:8:list:<hash>` doesn't exist | miss — one Postgres load, new price |
| After | `menu:7:…` keys unread | expire within their TTL, or evict |

Nothing was found, nothing was deleted, and no key scan ran. The only Redis writes in the whole sequence are one `INCR` and the fresh `SET`s under generation 8. Reverse the edit's order and step "Edit" breaks: bump at 7→8 *before* the `UPDATE` commits lets a read between them load the old price under `menu:8:` — where it then lives for the full TTL under the new generation, which is the one ordering this lesson refuses to get wrong.

## Seeing a generation bump
<!-- bite: 5829ab10-3c6d-4926-b672-10ec1e1f319d -->

One price change, from write to the next request.

![Invalidation with generations: reads use keys under menu generation 7; staff update the dish in Postgres first, then bump makes the generation 8, so the next request builds a menu:8 key, misses and loads the new price, while the old menu:7 keys are never read again and expire within the TTL.](../../../images/sb8-generations.svg)

## Step 2: HTTP caching, so phones don't even ask
<!-- bite: f30e5967-468d-4f24-9162-aaac597604a9 -->

Redis saves Postgres the work. HTTP caching can save the *request*.

**`ETag` and 304.** Express fingerprints every `res.json` body automatically; Flask's `make_conditional` does it in one line. Spring MVC's honest equivalent is a filter this subject has not needed until now: **`ShallowEtagHeaderFilter`**, which wraps the response, fingerprints the final body bytes, sets the `ETag` header, and answers `If-None-Match` revalidations with `304 Not Modified` and no body. Decided aloud, because the alternatives are real:

1. **Hand-build the fingerprint in the menu controller** (the siblings' shape). It forces the controller to serialise its own envelope before returning it — fighting `pick()`'s field selection and the presenter layer, which exist precisely so controllers don't spell bodies by hand — and it must be remembered on every cacheable route forever.
2. **`ShallowEtagHeaderFilter`, scoped to the menu paths** (this subject's choice). It sees the final rendered bytes exactly once, whatever object produced them, so the fingerprint is always of what the client actually received — envelope, meta and picked fields included. The cost is buffering, which is why it is scoped: `FilterRegistrationBean` url patterns `/menu` and `/menu/*`, order 4 (inside Security 1's numbered 1–3, beside the gate's later slot). Menu answers are small JSON; photo uploads and streams — the routes that must never buffer — are simply not in the patterns.

```java
    @Bean
    org.springframework.boot.web.servlet.FilterRegistrationBean<
            org.springframework.web.filter.ShallowEtagHeaderFilter> menuEtagFilter() {
        var registration = new org.springframework.boot.web.servlet.FilterRegistrationBean<
                org.springframework.web.filter.ShallowEtagHeaderFilter>();
        registration.setFilter(new org.springframework.web.filter.ShallowEtagHeaderFilter());
        registration.addUrlPatterns("/menu", "/menu/*");
        registration.setOrder(4);
        return registration;
    }
```

(added to `WebConfig`, beside the CORS mapping from Security 1; whether the pinned line's `ShallowEtagHeaderFilter` constructor and registration bean spell exactly this is on the live-check list.)

Try it:

```bash
curl -i http://localhost:8080/menu
# ETag: "9f2c..."
curl -i http://localhost:8080/menu -H 'If-None-Match: "9f2c..."'
# HTTP/1.1 304 Not Modified
```

(The filter still builds the response to work out the fingerprint, so this saves bandwidth, not our work. Redis is what saves our work.)

**`Cache-Control`** tells clients and proxies how long they may reuse a response without asking at all. The menu controller decides by whether someone is logged in — Authentication 3's resolver already offers `Optional<AuthUser>` for exactly this peek — and `Envelope`'s type doesn't change, only the wrapper does:

```java
    @GetMapping
    public ResponseEntity<Envelope<List<?>>> listMenu(
            java.util.Optional<com.mamaput.mamaput.auth.AuthUser> currentUser,
            ...existing listing parameters...) {
        // ...existing body: fetch, pick fields, build the envelope...
        String cacheControl = currentUser.isPresent()
                ? "private, max-age=0, must-revalidate"
                : "public, max-age=10";
        return ResponseEntity.ok()
                .header(org.springframework.http.HttpHeaders.CACHE_CONTROL, cacheControl)
                .body(envelope);
    }
```

(fragment only — the parameters, `pick` calls and meta are Listing 1's, unchanged; `getDish`'s handler takes the same header treatment.)

1. **`public, max-age=10`** for logged-out visitors: anyone (the phone, a CDN in front of us) can reuse this for 10 seconds — the same 10 seconds as the Redis TTL, deliberately one staleness budget spent in two places, not twenty.
2. **`private, max-age=0, must-revalidate`** when someone is logged in, because staff responses contain more. `private` means "only this person's own device may keep it", never a shared proxy; `max-age=0` with the `ETag` revalidation still saving the body bytes on repeat views.

And for anything personal (orders, payments, `/auth`, the new links and admin routes), send `Cache-Control: no-store`. A small change to a filter that already exists: Security 1's `SecurityHeadersFilter` owns `no-store` on `/auth/` today, and the honest edit is widening its one condition rather than minting a second filter that also stamps headers:

```java
        if (request.getRequestURI().startsWith("/auth/")
                || request.getRequestURI().startsWith("/orders")
                || request.getRequestURI().startsWith("/payments")
                || request.getRequestURI().startsWith("/links")) {
            response.setHeader("Cache-Control", "no-store");
        }
```

A shared computer at a cyber café shouldn't keep Ada's order history on its disk — or her payment references, or the staff link list.

## Worked example 2: the revalidation, counted
<!-- bite: 16e61906-a437-4c71-be1b-2fbb95cd0ad2 -->

A phone opens the menu at 12:30:00 and again at 12:31:00. The menu hasn't changed.

| Request | Headers sent | Answer | Body bytes |
|---|---|---|---|
| 12:30:00 | `GET /menu` | 200, `ETag: "9f2c…"`, `Cache-Control: public, max-age=10` | the full menu |
| 12:30:40 | `GET /menu` | phone's own copy reused (`max-age` fresh) — no request at all | 0 sent by us |
| 12:31:00 | `GET /menu` + `If-None-Match: "9f2c…"` | **304**, same `ETag` | 0 |
| later, after Mama edits a price | `If-None-Match: "9f2c…"` | fingerprint differs → **200**, new `ETag` | the full menu again |

The fingerprint is over the final body, so a price edit changes it in the same request that first serves the new price — there is no window where the tag says "same" while the menu says "different". And the server-side work saved is Redis's, not the filter's: the 12:31:00 request still renders (from cache) to compute the fingerprint, but the bytes home shrink to headers.

## Seeing an ETag revalidation
<!-- bite: 5617ac31-1f56-4bf0-9b74-dadcc13b6529 -->

The phone asks, then stops asking, then revalidates.

![HTTP caching on the menu: the first answer carries an ETag fingerprint and public max-age 10 for visitors, a repeat request inside max-age sends nothing at all, a revalidation with If-None-Match whose fingerprint still matches answers 304 with no body, a changed price changes the fingerprint and answers 200, and personal answers carry no-store.](../../../images/sb8-etag.svg)

## Step 3: rate limits, shared at last — and the Bucket4j trigger lands
<!-- bite: d8303a7e-c273-485c-9b28-0feca2b616fa -->

Security 1 left a known weakness, in its own written words: the buckets live in each process's memory, three copies triple the real limit, a restart resets everyone — and *"when Caching 2 moves limiters to a shared Redis store, Bucket4j's ready-made backends earn their dependency — that is the written trigger to revisit this choice."* The trigger has landed. The revisit is argued here, in the open, and its answer is more interesting than a yes.

**The three options, with 032's three objections re-examined:**

1. **Adopt Bucket4j with its Redis backend.** Objection 1 from 032 (Boot's parent does not manage Bucket4j's version) is *still true*: a new version line to pin and hand-verify. Objection 3 inverted: the shared store is now the hard problem, and Bucket4j does solve it — for a second library's worth of API (proxy builders, cache adapters, refill configurations) spent on exactly two counters.
2. **Fixed-window `INCR` in Redis** (the siblings' shape: one Lua script, `INCR` plus `EXPIRE` on first hit). Simple, and it *changes the numbers*: a fixed window lets 5 login failures land at the end of one window and 5 more at the start of the next — 10 guesses inside two seconds, where Security 1's continuous bucket allows exactly 5 and then one per 180 seconds. The lesson that taught the bucket's arithmetic would be silently untaught by its replacement.
3. **A Lua script that preserves 032's arithmetic** — continuous refill, same capacity/window numbers, same `Take` answers — executed atomically server-side over a hash of `{tokens, updated}`. Thirty lines of Lua, no new dependency, and the counters tested in 032 keep their meanings digit for digit. (This subject's choice.)

So: the revisit happened, the trigger was honoured by arguing it, and Bucket4j is declined *again* — with a new, narrower trigger written down in its place: if the limiters multiply beyond two shapes (per-route limits, per-user quotas, sliding-log windows), the library's backends earn the dependency then. A trigger that fires and is argued is a decision; a someday is not.

The store itself is a second Redis — the noeviction one, born now because this subject had no Redis before part 1 (the siblings' queue Redis simply takes this role from day one):

```bash
docker run -d --name mama-put-redis -p 6379:6379 redis:7 \
  redis-server --maxmemory 256mb --maxmemory-policy noeviction --save ""
```

with `mama.put.limits-redis-url=${REDIS_URL:redis://localhost:6379}` in `application.properties`, and its named factory + template beans beside part 1's in `CacheConfig`, behind `@ConditionalOnProperty` so the property's *absence* remains a meaningful state (below):

```java
@Configuration
public class LimitsConfig {

    @Bean
    @org.springframework.boot.autoconfigure.condition.ConditionalOnProperty(
            name = "mama.put.limits-redis-url")
    LettuceConnectionFactory limitsConnectionFactory(
            @Value("${mama.put.limits-redis-url}") String url) {
        LettuceConnectionFactory factory = new LettuceConnectionFactory(RedisURI.create(url));
        factory.setClientOptions(ClientOptions.builder()
                .timeoutOptions(TimeoutOptions.enabled(Duration.ofMillis(200)))
                .build());
        return factory;
    }

    @Bean("limitsRedisTemplate")
    @org.springframework.boot.autoconfigure.condition.ConditionalOnProperty(
            name = "mama.put.limits-redis-url")
    StringRedisTemplate limitsRedisTemplate(LettuceConnectionFactory limitsConnectionFactory) {
        return new StringRedisTemplate(limitsConnectionFactory);
    }

    @Bean
    BucketStore bucketStore(
            org.springframework.beans.factory.ObjectProvider<
                    @Qualifier("limitsRedisTemplate") StringRedisTemplate> limits,
            java.time.Clock clock) {
        StringRedisTemplate template = limits.getIfAvailable();
        return template == null
                ? new InMemoryBucketStore(clock)
                : new RedisBucketStore(template, clock);
    }
}
```

(the two-bean dance is one decision: property set → Redis store; property unset → the in-memory store. `@ConditionalOnProperty` presence is the switch, and `ObjectProvider` keeps the template optional without an ambiguous by-type lookup. Whether the pinned line's conditional wiring accepts this exact spelling heads the live-check list.)

The store interface takes Security 1's two call shapes — the general filter's `take`, the login guard's `peek` then `take` on failure:

```java
package com.mamaput.mamaput.shared;

public interface BucketStore {

    TokenBucket.Take take(String key, int capacity, long windowSeconds);

    boolean peek(String key, int capacity, long windowSeconds);

    long retryAfterSeconds(String key, int capacity, long windowSeconds);
}
```

`InMemoryBucketStore` is 032's two maps, extracted: a `ConcurrentHashMap<String, TokenBucket>` behind the same three verbs, the bucket built on first sight of a key with the injected `Clock`. It is both the property-unset production fallback and every test's store.

`RedisBucketStore` — the Lua script is the lesson, so it is printed whole; note `now` arrives as an argument (the injected `Clock`'s millis), which is what makes the script drivable from a test with chosen times instead of wall-clock sleeps:

```java
package com.mamaput.mamaput.shared;

import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.time.Clock;
import java.util.List;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;

public class RedisBucketStore implements BucketStore {

    private static final Logger LOGGER = System.getLogger(RedisBucketStore.class.getName());

    // Continuous refill, atomically: ARGV = capacity, window seconds, now millis, spend (1/0).
    // Returns {allowed, remaining floor, retry-after seconds} — TokenBucket.Take's three answers.
    private static final String LUA = """
            local capacity = tonumber(ARGV[1])
            local window = tonumber(ARGV[2])
            local now = tonumber(ARGV[3])
            local spend = tonumber(ARGV[4])
            local refill = capacity / window
            local data = redis.call('HMGET', KEYS[1], 'tokens', 'updated')
            local tokens = tonumber(data[1]) or capacity
            local updated = tonumber(data[2]) or now
            local elapsed = math.max(0, (now - updated) / 1000)
            tokens = math.min(capacity, tokens + elapsed * refill)
            local allowed = 0
            if tokens >= 1 then allowed = 1 end
            local retry = 0
            if allowed == 0 then retry = math.ceil((1 - tokens) / refill) end
            if spend == 1 then
              if allowed == 1 then tokens = tokens - 1 end
              redis.call('HSET', KEYS[1], 'tokens', tokens, 'updated', now)
              redis.call('EXPIRE', KEYS[1], window)
            end
            return {allowed, math.floor(tokens), retry}
            """;

    private final StringRedisTemplate redis;
    private final DefaultRedisScript<List<Long>> script;
    private final BucketStore fallback;
    private final Clock clock;

    public RedisBucketStore(StringRedisTemplate redis, Clock clock) {
        this.redis = redis;
        this.clock = clock;
        this.fallback = new InMemoryBucketStore(clock);
        this.script = new DefaultRedisScript<>();
        this.script.setScriptText(LUA);
        // the cast is the erasure tax: List.class alone will not convert to Class<List<Long>>
        this.script.setResultType((Class<List<Long>>) (Class<?>) List.class);
    }

    @Override
    public TokenBucket.Take take(String key, int capacity, long windowSeconds) {
        try {
            return run(key, capacity, windowSeconds, true);
        } catch (DataAccessException ex) {
            degraded(key, ex);
            return fallback.take(key, capacity, windowSeconds);
        }
    }

    @Override
    public boolean peek(String key, int capacity, long windowSeconds) {
        try {
            return run(key, capacity, windowSeconds, false).allowed();
        } catch (DataAccessException ex) {
            degraded(key, ex);
            return fallback.peek(key, capacity, windowSeconds);
        }
    }

    @Override
    public long retryAfterSeconds(String key, int capacity, long windowSeconds) {
        try {
            return run(key, capacity, windowSeconds, false).retryAfterSeconds();
        } catch (DataAccessException ex) {
            degraded(key, ex);
            return fallback.retryAfterSeconds(key, capacity, windowSeconds);
        }
    }

    private TokenBucket.Take run(String key, int capacity, long windowSeconds, boolean spend) {
        List<Long> result = redis.execute(script, List.of(key),
                String.valueOf(capacity), String.valueOf(windowSeconds),
                String.valueOf(clock.millis()), spend ? "1" : "0");
        return new TokenBucket.Take(result.get(0) == 1L,
                result.get(1).intValue(), result.get(2));
    }

    private void degraded(String key, DataAccessException ex) {
        LOGGER.log(Level.WARNING,
                "limits Redis unavailable for {0}, degrading to a local bucket: {1}",
                key, ex.getMessage());
    }
}
```

Three choices in that code, each argued:

1. **`EXPIRE` of one window, refreshed on every spend, is safe.** A bucket idle for a full window is full anyway ($capacity / window \times window = capacity$ refilled), so a key that expires exactly then is indistinguishable from a full bucket waiting. The expiry is also what finally answers 032's "the bucket maps never evict an address" leak: in the shared store the keys clean themselves up.
2. **When Redis is down, degrade to a local bucket — don't fail open.** The siblings' limiters commonly allow-through on Redis failure, and for a *cache* that's right (part 1). For the login guard it would disarm a security control exactly when the store is struggling. `RedisBucketStore` therefore carries an `InMemoryBucketStore` fallback: Redis down rolls every copy back to 032's per-process truth — weaker, honestly logged, never absent. Failing *closed* (refuse everyone) was rejected in the other direction: a Redis restart must not lock out every customer.
3. **`peek` doesn't write.** The spend flag separates the guard's check-before-verify from its record-on-failure, so merely *attempting* a login creates no key; only failures do.

The two consumers swap their maps for the store — `RateLimitFilter`'s `ConcurrentHashMap<String, TokenBucket> buckets` becomes a `BucketStore` constructor argument, its take line becoming:

```java
        TokenBucket.Take take = buckets.take(
                "general:" + request.getRemoteAddr(), CAPACITY, WINDOW_SECONDS);
```

and `LoginGuard`'s map likewise (`"login:" + email.toLowerCase()`, `check` → `peek`, `recordFailure` → `take`, `retryAfterSeconds` delegating). Their hand-built constructions in tests gain the store argument — an `InMemoryBucketStore` over the test's fixed clock, which makes the reason for the seam visible: the same arithmetic, driven by the same fake time as 032's tests, now through an interface.

Security 1's numbers do not move: general 600 per 900 seconds (≈40 a minute), login 5 failures per 900 seconds (one fresh guess per 180 seconds of refill) — now true across copies instead of per copy. This lesson adds no routes and no migration, so the pin stays at **47**.

## Worked example 3: five guesses, shared
<!-- bite: e253a92a-7c34-4750-afd4-f4fec43227e4 -->

An attacker tries one account's password across three web copies. The bucket is `login:ada@example.com`, capacity 5, window 900, refill $5 / 900$ a second — one token per 180 seconds.

| Moment | Copy | Script call | Bucket after | Answer |
|---|---|---|---|---|
| t | A | `take`, spend 1 | 5 → 4 tokens | allowed (failure 1 recorded) |
| t | B | `take`, spend 1 | 4 → 3 | allowed (2) |
| t | C | `take`, spend 1 | 3 → 2 | allowed (3) |
| t | A | `take`, spend 1 | 2 → 1 | allowed (4) |
| t | B | `take`, spend 1 | 1 → 0 | allowed (5) |
| t | C | `take`, spend 1 | 0, refill needs 180 s | **denied**, retry after 180 |
| t+179 s | any | `take` | 179/180 of a token | **denied**, retry after 1 |
| t+180 s | any | `take` | exactly 1, spent → 0 | allowed (one fresh guess) |

Per-process (before this lesson) the same walk gets 5 guesses *per copy* — 15 in total, then a restart resets even those. Shared, it gets 5, at a rate of one per three minutes thereafter, from whichever copy asks. The fixed-window sibling shape would instead allow 5 at the end of a window and 5 more two seconds into the next; the Lua above is 032's bucket wearing a shared store, which is the whole design.

## Seeing the shared bucket
<!-- bite: 771a8c38-00d4-4aa1-8e21-083263cea8f9 -->

Five failures spread over three copies, one shared count.

![Rate limits shared at last: three web copies ask one Redis bucket through one Lua script that refills continuously and spends atomically, so the login guard allows five failures for an account in total instead of fifteen, one fresh guess per 180 seconds thereafter; a Redis failure degrades each copy to its own local bucket with a warning, and noeviction keeps an attacker's counter from being evicted back to free guesses.](../../../images/sb8-shared-limits.svg)

## Step 4: testing the cache
<!-- bite: 019833da-4cb1-4f21-b858-2c99d2d95608 -->

Four tests, each pinning one promise made in the two lessons:

1. **The invalidation test**, the one that matters most — with `InMemoryCache`, a counting repository fake, and a price change between two reads:

```java
    @org.junit.jupiter.api.Test
    void showsTheNewPriceStraightAfterStaffChangeIt() {
        // MenuService over a fake repository and an InMemoryCache, built by hand as in Testing 1.
        var service = new com.mamaput.mamaput.menu.MenuService(
                fakeMenu, new com.mamaput.mamaput.shared.InMemoryCache(java.time.Clock.systemUTC()));
        var before = service.getOrThrow(1);

        fakeMenu.changePrice(1, 2000);          // the repository write...
        // ...and MenuService.change would bump here; this test drives change() itself:
        service.change(1, new com.mamaput.mamaput.menu.DishChanges(null, 2000, null, null));

        var after = service.getOrThrow(1);
        org.junit.jupiter.api.Assertions.assertNotEquals(before.priceNaira(), after.priceNaira());
        org.junit.jupiter.api.Assertions.assertEquals(2000, after.priceNaira());
    }
```

(fragments in testing-dialect: `DishChanges`' shape is Routing's, named here so the construction is checkable; the assertion that matters is *generation moved, next read is fresh*, with no TTL wait.)

2. **The Redis-down test**: point a `RedisCache` at a template whose factory targets a port where nothing listens (`redis://localhost:6399` — chosen empty so the run needs no container), and assert `getOrLoad` returns the loader's value. Connection refused is immediate on localhost, so the test is fast and flake-free; it exercises the real fail-open catch, not a stubbed one.
3. **The stampede test**: a counting loader that sleeps 50 ms, 20 threads released by one latch onto one key, against `InMemoryCache` (and, in the Redis walk, `RedisCache`): the loader runs **once**.
4. **The shared-bucket test**: two `RedisBucketStore`-shaped callers — or in the plain unit test, two `InMemoryBucketStore` instances over one shared fake — spend 3 and 2 against capacity 5; the sixth `take` is denied with retry-after 180 at a fixed clock, and allowed again at +180 s. The Lua script itself is exercised against the scratch Redis in this batch's verification, with the same chosen `now` values.

## The Java in this lesson
<!-- bite: 462d226e-9f11-45e4-81e4-2b6107bdec33 -->

1. **`FilterRegistrationBean<ShallowEtagHeaderFilter>` with url patterns**: MVC's own fingerprint filter, registered once and scoped — the framework answer to Express's automatic `ETag`, chosen over serialising in the controller because the filter fingerprints the bytes the client actually received.
2. **`Optional<AuthUser>` in a public handler**: Authentication 3's resolver offers the optional spelling for handlers that peek at identity without requiring it — here to choose `public` versus `private`, a header decision, not an access decision.
3. **A Lua script as a text block**: The refill-and-spend is one server-side atomic step; `DefaultRedisScript` ships it once and Lettuce caches its hash. Passing `now` as `ARGV` keeps the injected-`Clock` test seam from 032 alive across the network hop.
4. **`@ConditionalOnProperty` presence as a feature switch**: the limits store exists exactly when its URL is configured — the property's absence is a state with meaning (in-memory), which a default URL would erase.
5. **`ObjectProvider<@Qualifier(...) ...>`**: Optional-by-name injection without ambiguity — the qualified template may be absent, and `getIfAvailable()` says so in a value the code branches on.
6. **Degrade-don't-open**: `RedisBucketStore`'s fallback field is part of its constructor, not an accident of catching — the *policy* "limits survive Redis by weakening" is visible in the type, where the cache's opposite policy is visible in `RedisCache`'s catch-and-return-null.

## Your project so far
<!-- bite: 83bd8c76-5a5d-4aad-9586-d23534e7e604 -->

```text
mama-put/
├── src/main/resources/application.properties ← + mama.put.limits-redis-url (REDIS_URL overridable)
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── SecurityHeadersFilter.java   ← no-store widens: /auth/ /orders /payments /links
    │   ├── CacheConfig.java             ← + limits factory/template, conditional on the URL
    │   ├── LimitsConfig.java            ← NEW: BucketStore bean (Redis when configured, else in-memory)
    │   ├── BucketStore.java             ← NEW: take / peek / retryAfterSeconds over keys
    │   ├── InMemoryBucketStore.java     ← NEW: 032's maps behind the interface
    │   ├── RedisBucketStore.java        ← NEW: Lua continuous-refill script + local fallback
    │   ├── RateLimitFilter.java         ← per-process map → BucketStore ("general:" keys)
    │   └── WebConfig.java               ← + ShallowEtagHeaderFilter on /menu (registration bean)
    ├── auth/
    │   └── LoginGuard.java              ← per-process map → BucketStore ("login:" keys)
    └── menu/
        └── MenuController.java          ← Cache-Control public/private by login state
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: bccd9b0c-6990-4c12-8a69-39ce9ec70fed -->

1. **Invalidating before writing.** A request in between re-caches old data under the new generation. Write, then bump.
2. **Finding keys with `KEYS`.** It blocks Redis while it scans every key. Use generations (or delete exact keys you know).
3. **`public` on responses for logged-in users**, or caching personal data at all. Use `private` or `no-store`.
4. **Counters in the cache Redis.** `allkeys-lru` will evict an attacker's counter and hand back free guesses. Counters live in the `noeviction` store, on keys that expire with their window.
5. **Failing open a security control.** A cache may vanish and menus slow down; a login limiter that vanishes hands back unlimited guesses. Degrade to local, log loudly.
6. **ETagging everything.** A buffering fingerprint filter on uploads or streams is a memory bill with no benefit. Scope the patterns to the small, repeatable reads.

## Check your understanding
<!-- bite: 47a76bee-eddb-4d3a-8957-8edcf77256b4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5434ef27" -->
   Mama changes the price of jollof. With generations, which cache keys get deleted?

   - [x] None directly; the generation changes and old keys expire on their own
   - [ ] Every key starting with `menu:`
   - [ ] Only the jollof key
   - [ ] The whole cache Redis is flushed

   <details><summary>Answer</summary>

   `bump("menu")` increases the generation, so new requests build new keys; the old ones are never read again and expire within the TTL.

   </details>

2. <!-- q: open id="e1e61d1b" -->
   Why do we bump *after* writing to Postgres, not before?

   <details><summary>Answer</summary>

   If we bumped first, a request arriving between the bump and the write would miss the new generation's key, load the *old* data from Postgres, and cache it under the *new* generation, where it would stay for the whole TTL.

   </details>

3. <!-- q: exact id="f985a73d" answer="304" -->
   A phone sends `GET /menu` with `If-None-Match` set to the menu's current `ETag`. What status does it get?

   <details><summary>Answer</summary>

   **304** Not Modified: no body, the phone uses its own copy.

   </details>

4. <!-- q: mcq id="aba0d9aa" -->
   Which `Cache-Control` should `GET /orders` (Ada's own orders) send?

   - [x] `no-store`
   - [ ] `public, max-age=60`
   - [ ] `public, max-age=10`
   - [ ] No header; caches know

   <details><summary>Answer</summary>

   Personal data must not be stored by shared caches — or kept on a shared computer at all here. The widened `SecurityHeadersFilter` condition owns this answer for `/orders`, `/payments` and `/links` as well as `/auth/`.

   </details>

5. <!-- q: open id="ad75ba72" -->
   Before this lesson, why did three servers effectively triple the login rate limit, and what is the count now?

   <details><summary>Answer</summary>

   Each server counted failed logins in its own `TokenBucket` map, so an attacker spread over three servers got five tries on each — 15 in total, and a restart reset everyone. With the counts in the shared Redis bucket, all servers spend from one bucket: five tries in total, one fresh guess per 180 seconds of refill.

   </details>

6. <!-- q: mcq id="a3c5beba" -->
   Security 1 named a written trigger to revisit adopting Bucket4j. What happened to that trigger in this lesson?

   - [x] It fired — the shared store arrived — the choice was re-argued, and Bucket4j was declined again with a new trigger written down
   - [ ] Bucket4j was adopted with its Redis backend
   - [ ] The trigger was forgotten, as triggers in comments deserve
   - [ ] The limiters moved to a fixed-window `INCR` and Bucket4j became first choice

   <details><summary>Answer</summary>

   The trigger fired exactly as written (Caching 2, shared Redis store). Re-argued on the record: Boot's parent still doesn't manage Bucket4j's version, and a Lua script preserves 032's continuous-refill numbers without a second library's API. The new trigger — limiters multiplying beyond two shapes — is written in Step 3 where the next reader will find it.

   </details>

## Check your understanding: worked problems
<!-- bite: b6b864d0-08e0-4ed3-8da8-cdd13dcf68ab -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="0125cfa6" answer="90" -->
   The login bucket (capacity 5, window 900 seconds) is empty at time $t$. At $t + 90$ seconds, how many seconds must pass before one token is available?

   <details><summary>Answer</summary>

   Refill is $5 / 900$ a second, one token per 180 seconds. At $t + 90$ the bucket holds $90 / 180 = 0.5$ tokens. Remaining wait: $(1 - 0.5) / (1 / 180) = 90$ seconds. Answer **90**.

   </details>

2. <!-- q: exact id="f0e83483" answer="5" -->
   Three web copies share one login bucket (capacity 5). An attacker spends failures 2 on copy A, 2 on copy B and 1 on copy C, all in the same second. A sixth failure arrives at copy C a second later. How many failures were allowed in total?

   <details><summary>Answer</summary>

   All five spends draw one shared bucket: 5 → 4 → 3 → 2 → 1 → 0. The sixth is denied. Total allowed: **5** — where per-process buckets would have allowed up to 15.

   </details>

3. <!-- q: mcq id="4357b618" -->
   A phone revalidates the menu after Mama changes a price. The fingerprint over the new body differs from the stored `ETag`. What does it receive?

   - [x] 200 with the new body and a new `ETag`
   - [ ] 304 with the old body
   - [ ] 410 Gone
   - [ ] 200 with the old body, for consistency

   <details><summary>Answer</summary>

   200 with the new body. The `ShallowEtagHeaderFilter` fingerprints what this response *would* be; a different fingerprint is a different answer, served in full under its new tag.

   </details>

4. <!-- q: open id="c1a7d3e9" -->
   A fixed-window limiter counts 5 failures per clock window and resets at the boundary. Two failures land at 12:00:59 and three more guesses land at 12:01:00–12:01:01. Why does Security 1's continuous bucket refuse the sixth guess where the fixed window allows ten in two seconds?

   <details><summary>Answer</summary>

   The fixed window's allowance is a cliff: whatever the window holds resets entire at :00, so the budget refreshes in zero elapsed time. Continuous refill has no cliff — after 5 spends the bucket holds 0 and gains one token per 180 seconds, so at second 61 it holds at most $61/180$ of a token and the sixth guess waits. The Lua script preserves exactly that shape in the shared store.

   </details>

## Practice
<!-- bite: 70941827-f644-45bc-83b8-959ade1036c8 -->

1. Write the four tests from step 4 (invalidation, Redis-down, stampede, shared bucket at a fixed clock).
2. Confirm `bump("menu")` fires after every menu write including `setPhoto` and the worker's processed photo, and write the invalidation assertion for one of them.
3. Check the headers with `curl -sI` on `/menu` logged out and logged in, on `/orders`, and on `/payments/<reference>` — public, private, and `no-store` where each belongs.

**Done when** `GET /menu` hits Postgres at most once every 10 seconds per server under repeated requests, a staff edit shows on the very next request, stopping the cache container leaves the menu working, a repeated request with `If-None-Match` gets 304, and the login limit holds across two copies of the server: five failures total, the sixth denied wherever it arrives.

## Tradeoffs and limits
<!-- bite: bdf789ec-1f0f-4676-a3b2-758301091a7a -->

- **Generations orphan instead of delete.** The old keys cost memory until their TTL or eviction — bounded by the 128 MB cap and `allkeys-lru`, and the price of never scanning. A workload with hourly bulk edits would feel it; Mama's twice a day doesn't.
- **The ETag filter buffers.** Scoped to `/menu` it is a few kilobytes per response. The scoping is the safeguard; revisit the patterns before adding any route whose answer can grow.
- **Degrading limiters weaken silently-but-logged.** Copies running on local fallbacks during a Redis outage each allow their own five — Security 1's old truth, temporarily. The warning log is the only signal; an alert on it belongs to the observability arc, named here rather than built.
- **Bucket4j's trigger is rewritten, not retired.** Two limiter shapes fit in Lua comfortably. The third shape is the library's entrance fee becoming worth paying, and Step 3 says so where the next reader will look.

## Before moving on
<!-- bite: 43be1772-0d67-4e0e-bba9-0e687489bfa3 -->

The menu now comes from memory in a millisecond, stays honest when Mama edits it, survives the cache dying, and doesn't stampede at lunch. The rate limits are finally shared between servers, with Security 1's arithmetic intact.

Mama has a new use for all this. She's printing flyers and sending SMS for the December promo, and the link to the promo page is far too long for either. A short link is a tiny feature with a big problem inside it: when the SMS goes out, one link gets hundreds of clicks a second, which is exactly the kind of load a cache is for.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/048-short-links-1|Short Links 1: Codes, Redirects and Safe Destinations]]. Codes that can't collide, links that can only go where Mama trusts, and the right redirect.

## Related
<!-- bite: c1a01b0a-c8dd-43f9-b495-945d45331d32 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Previous: Caching with Redis 1]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]] — where the buckets, the trigger and the one `no-store` condition started
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Listing 1]] — the queries whose answers we now cache

## About this lesson
<!-- bite: 5016fb02-da6f-414c-86f3-29a106742904 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/045-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]. Written from that lesson in Spring idiom (generations as one `INCR` with write-then-bump argued and TTL kept as backstop; `ShallowEtagHeaderFilter` scoped to `/menu` chosen aloud over hand-serialising fingerprints in the controller, fingerprinting final bytes instead of DTOs; `Cache-Control` decided by `Optional<AuthUser>` at the handler and `no-store` widened inside Security 1's existing `SecurityHeadersFilter` instead of a new filter; Security 1's Bucket4j trigger landed and re-argued in the open — declined again, this time for a Lua script preserving the continuous-refill arithmetic digit for digit against the siblings' fixed-window `INCR`, with a rewritten trigger; the shared store as a conditional second Redis whose absence selects the in-memory store, degrading to a local bucket rather than failing open when it dies), against the post-Caching-1 state (pin 47, unchanged — HTTP caching and shared limits add no operations), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the generation walk (7 → 8 orphans the old keys), the revalidation table (304 on a matching fingerprint, 200 on a changed price), the shared-bucket timeline (5 shared, retry-after 180, exactly one token at +180 s, the fixed-window 10-in-2-seconds contrast) and the Lua script's arithmetic were modelled in the batch diagram script (`scripts/diagrams/spring_batch8.py`, asserted before drawing) and the script itself exercised verbatim on a labelled scratch `redis:7-alpine` — but no Maven resolution, no filter registration ordering, no `ShallowEtagHeaderFilter` binding, no `@ConditionalOnProperty` wiring, no Lettuce script execution and no HTTP answer was observed, there being no Spring jars locally and no network installs; the conditional-bean spelling, `DefaultRedisScript<List>` result typing and the filter's order against the unnumbered gate head this batch's live-check list. Lessons pin `redis:7` and `postgres:17`.
- **Level:** Advanced. Lesson 47, part 2 of 2 on caching, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers invalidation with generations (write, then bump, TTL as backstop), HTTP caching with `Cache-Control`, `ETag` via a scoped fingerprint filter and `no-store` for personal routes, rate limits shared through one atomic Lua bucket — Security 1's Bucket4j revisit landed and argued — and testing the cache.
