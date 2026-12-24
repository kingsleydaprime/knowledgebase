---
id: 36ba4784-3fad-414c-9dc8-389af9d1618b
---

# Caching with Redis 1: Cache-Aside, at the Right Layer

**A cache keeps a copy of an answer, so that the next person who asks gets it faster.**

## Before you start
<!-- bite: 44bb88fd-35ed-483e-bfc5-c087acefb4cb -->

You should have the menu list from [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Listing 1]], and the permissions from [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]].

After this lesson you will be able to:

1. Decide what may be cached, and how old a copy may be.
2. Keep copies in Redis, so that the app still works when Redis doesn't.
3. Stop a hundred people from asking the database the same thing at once.
4. Say why a copy may be shown, but must never decide.

## What a cache is
<!-- bite: 88356e87-b101-481a-9880-047b36aef778 -->

At lunch, hundreds of phones open the menu every minute. Each time we ask the database, sort the dishes, and get the same answer as a second ago. Mama changes the menu perhaps twice a day.

A **cache** is a place for copies. The first person asks the database, and we keep the answer for ten seconds. Everybody else gets the copy.

Until now, `GET /menu` asks PostgreSQL every single time. That works. But the same database also takes the orders, and at half past twelve it has better things to do.

A cache isn't free, though. You pay for it with truth. A copy says how things *were*. So the first question is never "how do we cache this?" but "how old may this be?"

## Think of it like this
<!-- bite: 0008a4cb-6428-4cde-becb-aeb9f920b5c5 -->

Customers keep asking Mama what jollof costs. Each time she looks into her notebook. So she writes the prices on a board next to the counter. Now they read the board, and Mama can cook.

If she changes a price in the notebook and forgets the board, the board is wrong. Every cache has this problem.

**Where the picture stops working.** A board stays until somebody wipes it. Our copies wipe themselves after ten seconds, whether anything changed or not.

## Terms used in this lesson
<!-- bite: 9628c1c1-3051-4ba8-84c8-ff68e4b14415 -->

1. **Redis**: A small, very fast database that keeps everything in memory. **Valkey** grew out of Redis and understands the same commands. Both work here.
2. **Hit** and **miss**: The copy was there, or it wasn't.
3. **TTL** (time to live): How long a copy lives before Redis deletes it.
4. **Stale**: The copy says something that isn't true any more.
5. **Cache-aside**: Look for the copy. If there's none, ask the database and keep the answer. The app does this itself, "aside" from the database.
6. **Stampede**: A copy ends, and everybody asks the database at the same moment.

## Step 1: how old may it be?
<!-- bite: 358fd19e-73fe-4391-82a9-fbac4aebb9c2 -->

| What | How often it changes | How old may it be? | Cache it? |
|---|---|---|---|
| Names, prices, photos | A few times a day | Seconds | Yes |
| Portions left | With every order | About 10 seconds | Yes |
| Ada's orders | Often | Not at all | No |
| Is it paid? | Once | Not at all | No |

Portions change with every order. Isn't it dangerous to show an old number?

No, because of one rule: **the copy is for looking, the database is for deciding.** The menu says "3 left", but there are none. Ada orders one. The order doesn't ask the copy. It runs `UPDATE … WHERE portions_left >= …` in the database, and gets a clear no. She's disappointed, but nobody sold a plate that doesn't exist.

## Step 2: a Redis for copies
<!-- bite: 314e31fe-b0e2-4f32-97b3-1d0847ec299a -->

Install it with `sudo apt install redis-server` on Ubuntu, `sudo dnf install valkey valkey-compat-redis` on Fedora, or `brew install redis` on a Mac. On Windows, use Ubuntu inside WSL. Then start one just for the copies, in its own terminal:

```bash
redis-server --port 6380 --maxmemory 128mb --maxmemory-policy allkeys-lru --save ""
```

1. **`--maxmemory 128mb`**: It never takes more memory than that.
2. **`allkeys-lru`**: When it's full, it throws away what nobody has used for the longest time. For copies that's fine: we can always make them again.
3. **`--save ""`**: It never writes to the disk. After a restart it's empty, and a few seconds later it's full again.

In `pom.xml`. Spring Boot knows the version:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-data-redis</artifactId>
</dependency>
```

In `application.properties`:

```properties
spring.data.redis.url=${CACHE_REDIS_URL:redis://localhost:6380}
spring.data.redis.connect-timeout=200ms
spring.data.redis.timeout=200ms
```

The 200 milliseconds matter. The usual waiting time is a whole minute. If Redis hangs, every customer would hang with it.

The tests must not depend on copies that another test left behind. So in `src/test/resources/config/application.properties` we give them an address where nobody lives:

```properties
spring.data.redis.url=redis://localhost:1
```

That's also a good test by itself: the whole app must work without Redis.

## Step 3: a cache that may fail
<!-- bite: 9b73fec0-df08-4c7f-9a33-0b3e62028206 -->

`shared/Cache.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.function.Supplier;
import tools.jackson.core.type.TypeReference;

/** Keeps copies of answers for a short time. Use it for looking, never for deciding. */
public interface Cache {

    /** The copy, if there's one. Or else what load gives, and that is the copy from now on. */
    <T> T get(String key, Duration keepFor, TypeReference<T> type, Supplier<T> load);
}
```

`shared/RedisCache.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ThreadLocalRandom;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

/** Without Redis the app is slower, but it works. */
@Component
@Profile("postgres")
public class RedisCache implements Cache {

    private static final Logger LOG = LoggerFactory.getLogger(RedisCache.class);
    private static final long PAUSE_NANOS = Duration.ofSeconds(5).toNanos();

    private final StringRedisTemplate redis;
    private final ObjectMapper objectMapper;
    private final ConcurrentHashMap<String, CompletableFuture<Object>> loading = new ConcurrentHashMap<>();
    private volatile long pausedAt = System.nanoTime() - PAUSE_NANOS;

    public RedisCache(StringRedisTemplate redis, ObjectMapper objectMapper) {
        this.redis = redis;
        this.objectMapper = objectMapper;
    }

    @Override
    @SuppressWarnings("unchecked")   // the same key always has the same type
    public <T> T get(String key, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
        T copy = read(key, type);
        if (copy != null) {
            return copy;
        }
        CompletableFuture<Object> mine = new CompletableFuture<>();
        CompletableFuture<Object> first = loading.putIfAbsent(key, mine);
        if (first != null) {
            return (T) waitFor(first);   // somebody is asking the database already
        }
        try {
            T value = load.get();
            write(key, value, keepFor);
            mine.complete(value);
            return value;
        } catch (RuntimeException | Error ex) {
            mine.completeExceptionally(ex);
            throw ex;
        } finally {
            loading.remove(key);
        }
    }

    private static Object waitFor(CompletableFuture<Object> first) {
        try {
            return first.join();
        } catch (CompletionException ex) {
            if (ex.getCause() instanceof RuntimeException real) {
                throw real;   // "dish not found" stays "dish not found"
            }
            throw ex;
        }
    }

    private <T> T read(String key, TypeReference<T> type) {
        String json = ask("read " + key, () -> redis.opsForValue().get(key));
        try {
            return json == null ? null : objectMapper.readValue(json, type);
        } catch (JacksonException ex) {
            LOG.warn("can't read the copy {}, maybe an older version wrote it", key);
            return null;
        }
    }

    private void write(String key, Object value, Duration keepFor) {
        String json = objectMapper.writeValueAsString(value);
        // Up to a tenth longer, so that copies made together don't all end together.
        Duration longer = Duration.ofMillis(ThreadLocalRandom.current().nextLong(keepFor.toMillis() / 10 + 1));
        ask("write " + key, () -> {
            redis.opsForValue().set(key, json, keepFor.plus(longer));
            return null;
        });
    }

    /** Asks Redis. If it doesn't answer, we get null and leave it alone for 5 seconds. */
    private <T> T ask(String what, Supplier<T> question) {
        if (System.nanoTime() - pausedAt < PAUSE_NANOS) {
            return null;
        }
        try {
            return question.get();
        } catch (DataAccessException ex) {
            pausedAt = System.nanoTime();
            LOG.warn("Redis can't {}: {}. We go on without it.", what, ex.getClass().getSimpleName());
            return null;
        }
    }
}
```

Follow `get` once with a copy and once without. Then look at four details:

1. **Redis is down.** `ask` catches the error and returns `null`. That looks like a miss, so we ask the database. It then leaves Redis alone for 5 seconds. Without that pause, each request would wait 200 milliseconds again, and twice.
2. **Everybody asks at once.** The first one puts its `CompletableFuture` into `loading`. The others find it there and wait for the same answer. This works inside one program. Three copies of the app ask three times, and that's fine. Now and then somebody who comes a moment too late asks once more. That's fine, too.
3. **All copies end together.** If you make fifty copies in the same second, they'd all end in the same second. So each one lives up to a tenth longer, by chance.
4. **An error isn't kept.** If the dish doesn't exist, everybody who waited gets the same "not found", and the next one asks again.

The default profile has no database. There a copy would save nothing. `shared/NoCache.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.function.Supplier;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;
import tools.jackson.core.type.TypeReference;

/** Without PostgreSQL the menu is in memory already, so a copy would save nothing. */
@Component
@Profile("!postgres")
public class NoCache implements Cache {

    @Override
    public <T> T get(String key, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
        return load.get();
    }
}
```

Spring also has a ready-made way: you write `@Cacheable` above a method. It's one line, and in many projects it's the right choice. We write our own, so that you see what's inside. And `@Cacheable` would throw the error to the customer when Redis is down, unless you tell it not to.

## Seeing cache-aside
<!-- bite: ddc61fa3-c071-43d5-8e06-553bc82c7468 -->

![A request for the menu looks into Redis first. If the copy is there, the answer goes straight back. If not, or if Redis doesn't answer within 200 milliseconds, one request asks PostgreSQL, the others wait for it, and the answer is kept for 10 to 11 seconds.](../../../images/sb8-cache-aside.svg)

## Step 4: where to put it
<!-- bite: 46fef2d9-84ab-4877-ab03-f729e7b40a36 -->

It would be easy to keep the whole answer, exactly as it goes over the wire. But the staff sees `portionsLeft`, and customers don't. One day the staff's answer lands in the cache, and every customer gets it.

So we keep the **dishes**, in `MenuService`, and decide afterwards who sees what:

```text
request → controller (who may see what?) → MenuService → cache → repository → PostgreSQL
```

In `menu/MenuService.java`:

```java
    private static final Duration KEEP_FOR = Duration.ofSeconds(10);
    private static final TypeReference<Page<Dish>> PAGE = new TypeReference<>() { };
    private static final TypeReference<Dish> DISH = new TypeReference<>() { };

    private final MenuRepository menuRepository;
    private final Cache cache;
```

```java
    public MenuService(MenuRepository menuRepository, Cache cache) {
        this.menuRepository = menuRepository;
        this.cache = cache;
    }
```

```java
    public Page<Dish> list(ListMenuQuery query) {
        return cache.get("menu:list:" + query, KEEP_FOR, PAGE, () -> menuRepository.list(query));
    }
```

```java
    /** For looking. The answer may be some seconds old. */
    public Dish show(long dishId) {
        return cache.get("menu:dish:" + dishId, KEEP_FOR, DISH, () -> getOrThrow(dishId));
    }
```

```java
    /** For deciding. This one always asks the database. */
    public Dish getOrThrow(long dishId) {
        return menuRepository.findById(dishId)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }
```

Two methods for one dish, and their names tell you what they're for. The three menu controllers use `show` where they answer `GET /menu/{dishId}`. Everybody else keeps `getOrThrow`.

**Be careful with `change`.** It reads the dish, sets the new price, and writes the *whole* dish back. If it called `show`, and so read the copy, this could happen:

| Time | What happens | Portions in the database |
|---|---|---|
| 12:00:00 | Somebody opens the menu. The copy says 20. | 20 |
| 12:00:05 | 15 plates are sold | 5 |
| 12:00:06 | Tunde changes the price. He reads 20 from the copy, and writes 20 back. | **20** |

Fifteen sold plates are back on the menu, and nobody made a mistake that you could see. That's what "never for deciding" means.

The key for a list is the whole question: `"menu:list:" + query`. A record writes out all its values, so the same question always makes the same key. Somebody could ask a million different questions to fill our Redis. Then `maxmemory` and `allkeys-lru` throw away what nobody uses.

## Step 5: the tests
<!-- bite: 51104523-53a9-4872-b4d0-7fd93209b069 -->

`shared/RedisCacheTest.java` needs the Redis from step 2:

```java
package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.connection.lettuce.LettuceClientConfiguration;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.json.JsonMapper;

/** Needs a Redis, like the other tests need a PostgreSQL. */
class RedisCacheTest {

    private static final TypeReference<List<Integer>> NUMBERS = new TypeReference<>() { };
    private static final String REDIS = System.getenv().getOrDefault("TEST_REDIS_URL", "redis://localhost:6380");

    private final List<LettuceConnectionFactory> connections = new ArrayList<>();
    private final StringRedisTemplate redis = connect(REDIS);
    private final RedisCache cache = new RedisCache(redis, new JsonMapper());
    private final String key = "test:" + UUID.randomUUID();
    private final AtomicInteger loads = new AtomicInteger();

    private StringRedisTemplate connect(String url) {
        LettuceConnectionFactory factory = new LettuceConnectionFactory(
                LettuceConnectionFactory.createRedisConfiguration(url),
                LettuceClientConfiguration.builder().commandTimeout(Duration.ofSeconds(1)).build());
        factory.afterPropertiesSet();
        factory.start();
        connections.add(factory);
        return new StringRedisTemplate(factory);
    }

    @AfterEach
    void cleanUp() {
        redis.delete(key);
        connections.forEach(LettuceConnectionFactory::destroy);
    }

    private List<Integer> get(RedisCache from) {
        return from.get(key, Duration.ofSeconds(10), NUMBERS, () -> List.of(loads.incrementAndGet()));
    }

    @Test
    void theSecondOneGetsTheCopy() {
        assertEquals(List.of(1), get(cache));
        assertEquals(List.of(1), get(new RedisCache(redis, new JsonMapper())));   // another copy of the app
        long millis = redis.getExpire(key, TimeUnit.MILLISECONDS);
        assertTrue(millis > 9_000 && millis <= 11_000, "it ends by itself, in " + millis + " ms");
    }

    @Test
    void whenTheCopyEndsAHundredPeopleAskOnce() throws Exception {
        CountDownLatch start = new CountDownLatch(1);
        List<Future<List<Integer>>> answers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(100)) {
            for (int i = 0; i < 100; i++) {
                answers.add(threads.submit(() -> {
                    start.await();
                    return cache.get(key, Duration.ofSeconds(10), NUMBERS, () -> {
                        sleep(200);   // a slow question
                        return List.of(loads.incrementAndGet());
                    });
                }));
            }
            start.countDown();
        }
        for (Future<List<Integer>> answer : answers) {
            assertEquals(List.of(1), answer.get());
        }
    }

    @Test
    void anErrorIsNotKeptAndKeepsItsName() throws Exception {
        CountDownLatch busy = new CountDownLatch(1);
        try (var threads = Executors.newSingleThreadExecutor()) {
            threads.submit(() -> cache.get(key, Duration.ofSeconds(10), NUMBERS, () -> {
                busy.countDown();
                sleep(300);
                throw new IllegalArgumentException("no such dish");
            }));
            busy.await();
            assertThrows(IllegalArgumentException.class, () -> get(cache));   // it waited for the other one
        }
        assertEquals(List.of(1), get(cache));
    }

    @Test
    void anOldCopyThatNobodyUnderstandsIsReplaced() {
        redis.opsForValue().set(key, "{\"another\": \"shape\"}");
        assertEquals(List.of(1), get(cache));
        assertEquals(List.of(1), get(cache));
    }

    @Test
    void withoutRedisEveryoneStillGetsAnAnswer() {
        RedisCache alone = new RedisCache(connect("redis://localhost:1"), new JsonMapper());
        assertEquals(List.of(1), get(alone));
        long began = System.nanoTime();
        assertEquals(List.of(2), get(alone));
        assertTrue(System.nanoTime() - began < 50_000_000, "the second one shouldn't even try Redis");
    }

    private static void sleep(long millis) {
        try {
            Thread.sleep(millis);
        } catch (InterruptedException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
```

`menu/MenuServiceTest.java` plays the table from step 4. Its cache never forgets anything, which is the worst case:

```java
package com.mamaput.mamaput.menu;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.Cache;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;
import org.junit.jupiter.api.Test;
import tools.jackson.core.type.TypeReference;

class MenuServiceTest {

    /** A cache that never forgets: every copy is as old as it can be. */
    private static class StaleCache implements Cache {
        private final Map<String, Object> copies = new HashMap<>();

        @Override
        @SuppressWarnings("unchecked")
        public <T> T get(String key, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
            return (T) copies.computeIfAbsent(key, missing -> load.get());
        }
    }

    @Test
    void aNewPriceDoesNotBringSoldPlatesBack() {
        InMemoryMenuRepository repository = new InMemoryMenuRepository();
        MenuService service = new MenuService(repository, new StaleCache());
        long id = service.add(new NewDish("Cache test rice", 1500, 20)).id();
        assertEquals(20, service.show(id).portionsLeft());   // now there's a copy that says 20
        repository.restock(id, -15);                          // 15 plates are sold

        service.change(id, new DishChanges(null, 2000, null, null));
        assertEquals(5, repository.findById(id).orElseThrow().portionsLeft());
    }
}
```

Two old tests build a `MenuService` by hand. In `OrderOwnershipTest` and `OrdersServiceTest`, give it a `new NoCache()` as the second value.

## Trying it
<!-- bite: d8281b4d-d823-42bd-b5cd-2f5a516dc43d -->

We put 20,000 dishes into the menu, so that sorting them takes a moment. Then we asked for `GET /v2/menu`, first with the app from the last lesson and then with this one. Everything ran on one laptop:

| | Without a cache | With Redis |
|---|---|---|
| One request after the other | 17.2 ms each | 3.6 ms each |
| 2,000 requests, 50 at a time | 8.6 s | 2.4 s |
| Looks into the table `dishes` | 1,929 | 0 |

With a menu of ten dishes you'd hardly notice a difference. Sorting ten rows takes PostgreSQL no time at all, and Redis has to be asked, too. **Measure before you add a cache.** Every cache brings a new way to be wrong.

Next, a hundred customers asked for the same dish at the same moment, without a copy. The database was asked once.

And without any Redis at all, 2,000 requests still got their answer, all with `200`. The log said:

```text
WARN … RedisCache : Redis can't read menu:list:…: RedisConnectionFailureException. We go on without it.
```

Last, the nastiest case. We froze Redis with `kill -STOP`. It was still there, but it didn't answer. The first request took 250 ms, and the next ones 18 ms.

You can look at the copies yourself:

```bash
redis-cli -p 6380 keys '*'            # only on your own computer: with many keys it blocks everything
redis-cli -p 6380 get menu:dish:1
redis-cli -p 6380 ttl menu:dish:1     # seconds until it ends
```

## The Java in this lesson
<!-- bite: 57f135be-3f00-444c-b647-67e8789fa19a -->

1. **`Supplier<T>`**: A piece of work that gives you a `T` when you call `get()`. We only call it when there's no copy.
2. **`CompletableFuture`**: A box for an answer that comes later. `join()` waits until it's in there.
3. **`putIfAbsent`**: Puts something into the map only if the key is free. It returns what was there before, so exactly one thread gets `null` and knows that it's the first.
4. **`TypeReference<Page<Dish>>`**: Tells the JSON library what's inside the page.
5. **`volatile`**: When one thread changes the value, all the others see it at once.

## Your project so far
<!-- bite: 650927e9-6d78-4f04-a9fb-05ea4688cb9c -->

```text
mama-put/
├── pom.xml                                       ← + data-redis
└── src/
    ├── main/
    │   ├── java/com/mamaput/mamaput/
    │   │   ├── shared/Cache · RedisCache · NoCache   ← NEW
    │   │   └── menu/
    │   │       ├── MenuService.java              ← list and show use the cache
    │   │       └── the three controllers         ← show instead of getOrThrow
    │   └── resources/application.properties      ← + spring.data.redis.…
    └── test/
        ├── java/com/mamaput/mamaput/
        │   ├── shared/RedisCacheTest.java        ← NEW
        │   └── menu/MenuServiceTest.java         ← NEW
        └── resources/config/application.properties   ← + an address without a Redis
```

## Common pitfalls
<!-- bite: 03830f4e-b0cd-4e0a-9d78-437682850dde -->

1. **Deciding with a copy.** Reading it, changing it and writing it back counts as deciding, too.
2. **Keeping whole answers.** Sooner or later somebody gets the answer that was meant for somebody else.
3. **A copy without an end.** If you ever forget to delete it, it's wrong for good.
4. **An app that dies with its cache.** Short waiting times, catch the error, and ask the database.
5. **A cache that's dead for weeks.** The app works without it, so nobody notices. Look for that `WARN` in your log.

## Check your understanding
<!-- bite: 82deb3e9-ea7c-4ba0-97db-1ce5e7ae9bff -->

Try each one before you open the answer.

1. <!-- q: open id="3903a44a" -->
   The menu shows 2 portions of jollof, but really there are none. Ada orders one. What happens, and why is it safe?

   <details><summary>Answer</summary>

   She gets `not-enough-portions`. The old number was only for looking. The order asks the database.

   </details>

2. <!-- q: exact id="067ad72f" answer="3" -->
   A copy ends, and 300 people ask at the same moment. The app runs three times, and each copy of it gets 100 of them. How often is the database asked?

   <details><summary>Answer</summary>

   **3** times. In each program, the first one asks and the other 99 wait for it. The three programs don't know about each other.

   </details>

3. <!-- q: exact id="66f2af3a" answer="11" -->
   We keep a copy for 10 seconds, and up to a tenth longer. After how many seconds, at the latest, does a customer see Mama's new price?

   <details><summary>Answer</summary>

   **11**. In the next lesson it will be much sooner.

   </details>

4. <!-- q: open id="00123a86" -->
   Redis goes down at half past twelve. What do the customers notice?

   <details><summary>Answer</summary>

   Almost nothing. Every 5 seconds a few requests wait up to 200 milliseconds. All the others go straight to the database. It has more to do now, so somebody should look at the log.

   </details>

5. <!-- q: mcq id="956dba7b" -->
   Why do we keep the dishes, and not the finished answer?

   - [x] The staff may see more than the customers, so the same answer isn't right for everyone
   - [ ] The answers are too big for Redis
   - [ ] Spring can't keep answers
   - [ ] Dishes live longer than answers

   <details><summary>Answer</summary>

   Only the part that's the same for everybody may be shared. Who sees what is decided afterwards, for each request.

   </details>

6. <!-- q: mcq id="953de35a" -->
   Somebody asks for dish 999 twice in one second. There's no such dish. How often is the database asked?

   - [x] Twice, because an error isn't kept
   - [ ] Once, and then the copy says "not found"
   - [ ] Never
   - [ ] Once for each copy of the app

   <details><summary>Answer</summary>

   `getOrThrow` throws, so there's nothing to keep. Looking for one id is cheap, so we leave it like that.

   </details>

## Practice
<!-- bite: 1cbc0aa6-3fdb-4efc-acd0-a9401466a429 -->

1. Let `change` use `show` instead of `getOrThrow`. Which test fails, and with which numbers? Put it back.
2. Start the app without Redis and open the menu a few times. How often does the `WARN` come? Then start Redis. How long does it take until `keys '*'` shows something?
3. Add `KEEP_FOR` to `application.properties`, so that Mama can change it without a new program. What would you choose for a busy Friday?

**Done when** the menu comes from Redis, an order for a sold-out dish is still refused, and stopping Redis stops nobody.

## Before moving on
<!-- bite: 7d2ae4a2-cdc9-4c90-ac9e-8ffb98241361 -->

The menu is fast now, and it survives a dead Redis. But when Mama changes the price of jollof, some customers see the old one for up to 11 seconds. And every phone still asks us each time, even when nothing has changed.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]. We make changes show at once, and let the phones keep a copy, too.

## Related
<!-- bite: 5589ced1-dde8-4c45-b911-28207f1888c4 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/045-payments-and-webhooks-5|Previous: Payments and Webhooks 5]]
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|Listing 1]]: the questions that become keys

## About this lesson
<!-- bite: bb4f0ee8-d66b-4ff1-91ad-0ce995a18933 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey 9.0.9. We used Valkey for everything here, and didn't try Redis itself. All tests pass. The numbers in "Trying it" are from one laptop, where the app, the database and the program that asked all ran together, so yours will be different. We broke it on purpose seven times (`change` reads the copy, everybody asks at once, copies without an end, a Redis error reaches the customer, no pause after an error, "not found" loses its name, an old copy that nobody can read), and the tests noticed each one. We didn't try several copies of the app at the same time.
- **Level:** Advanced. Lesson 46, part 1 of 2 on caching, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what may be cached and how old it may be, keeping copies in Redis, an app that works without its cache, a hundred people who ask at once, and why a copy must never decide.
