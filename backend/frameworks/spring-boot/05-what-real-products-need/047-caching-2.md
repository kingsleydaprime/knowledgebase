---
id: d8b0d76a-f627-46a0-9ab0-df5f0607206a
---

# Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits

**When the real data changes, nobody should get the old copy any more.**

## Before you start
<!-- bite: 329ebe34-9200-4bed-be04-52096bd981ba -->

You should have the cache from [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]], and the limits for passwords from [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]].

After this lesson you will be able to:

1. Make every old copy useless with one small number.
2. Say why the order of "write" and "tell the cache" matters.
3. Let phones keep the menu, without showing anybody what isn't theirs.
4. Count wrong passwords once for all copies of the app.

## What invalidation is
<!-- bite: 84b4b74b-f31b-4590-b0e6-a1c59871e94b -->

When Mama changes the price of jollof, customers still see the old one for up to 11 seconds. **Invalidation** means: we throw the old copies away as soon as something changes.

There's an old joke that only two things in programming are really hard: giving things good names, and knowing when to throw a copy away. In this lesson we do the second one three times: in Redis, on the phones, and for a number that several programs count together.

## Think of it like this
<!-- bite: 2fc89f2e-761a-44ba-b186-023c760af876 -->

Mama has printed menus on all the tables. A price changes. She could walk around and search for each printed menu that has jollof on it. Or she writes on the wall: "Only menus with a **blue** corner are valid." The old ones have a red corner. Nobody has to find them. They're simply not read any more.

**Where the picture stops working.** Somebody has to pick up the old paper one day. Our old copies disappear by themselves after 11 seconds.

## Terms used in this lesson
<!-- bite: 04194ea6-7e13-4872-af94-0502687ec8a8 -->

1. **Generation**: A number that's part of every key. It's the color of the corner.
2. **`Cache-Control`**: A header that tells phones and other programs on the way whether they may keep an answer, and for how long.
3. **`ETag`**: A fingerprint of the answer. A phone sends it back and asks: "Is it still this one?"
4. **`304 Not Modified`**: "Yes, still that one." There's no body, so it's a very short answer.
5. **`Vary`**: A header that lists what the answer depends on.

## Step 1: one number makes all copies old
<!-- bite: bba640bd-a9e6-4109-bfc4-c4eb19fa7f17 -->

Which copies hold the price of jollof? `menu:dish:1`, of course. But also page 1, the search for "rice", everything under 2,000 naira… We can't know them all, and searching through all of Redis is slow.

So every key gets a number: `menu:7:dish:1`. The number is in Redis, under `gen:menu`. When something changes, we raise it to 8. From now on, everybody asks for `menu:8:…`, which doesn't exist yet. The copies with a 7 are never read again.

`shared/Cache.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.function.Supplier;
import tools.jackson.core.type.TypeReference;

/** Keeps copies of answers for a short time. Use it for looking, never for deciding. */
public interface Cache {

    /** The copy, if there's one. Or else what load gives, and that is the copy from now on. */
    <T> T get(String group, String key, Duration keepFor, TypeReference<T> type, Supplier<T> load);

    /** Something in this group is different now, so nobody gets the old copies any more. */
    void changed(String group);
}
```

In `shared/RedisCache.java`, `get` builds its key first. The rest of it stays:

```java
    public <T> T get(String group, String name, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
        String key = group + ":" + generation(group) + ":" + name;   // before we load
```

And these three are new:

```java
    @Override
    public void changed(String group) {
        if (!TransactionSynchronizationManager.isSynchronizationActive()) {
            nextGeneration(group);
            return;
        }
        // Until the transaction ends, everybody else still reads the old rows.
        TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
            @Override
            public void afterCommit() {
                nextGeneration(group);
            }
        });
    }
```

```java
    private String generation(String group) {
        String number = ask("read gen:" + group, () -> redis.opsForValue().get("gen:" + group));
        return number == null ? "0" : number;
    }
```

```java
    private void nextGeneration(String group) {
        ask("raise gen:" + group, () -> redis.opsForValue().increment("gen:" + group));
    }
```

In `shared/NoCache.java`, `get` gets the group as well, and `changed` does nothing:

```java
    @Override
    public void changed(String group) {
        // there are no copies
    }
```

**The order matters twice.**

1. **Read the number before you load.** Say somebody loads the old price, and at that moment it changes. Then they save the old price under the old number, where nobody looks. If they read the number afterwards, the old price would get the *new* number.
2. **Raise the number after the change is really there.** Inside a transaction, all others still see the old rows until the end. If we raise the number too early, somebody loads the old price under the new number. So `changed` looks: is there a transaction? Then it waits for the commit.

The second one isn't just theory. `PhotoService.setPhoto` runs in a transaction, because of the job that it writes down.

Now everyone who changes the menu says so. In `menu/MenuService.java`:

```java
    public Page<Dish> list(ListMenuQuery query) {
        return cache.get("menu", "list:" + query, KEEP_FOR, PAGE, () -> menuRepository.list(query));
    }
```

```java
    /** For looking. The answer may be some seconds old. */
    public Dish show(long dishId) {
        return cache.get("menu", "dish:" + dishId, KEEP_FOR, DISH, () -> getOrThrow(dishId));
    }
```

```java
    public Dish add(NewDish input) {
        Dish dish = menuRepository.create(input.name(), input.priceNaira(), input.portionsLeft());
        cache.changed("menu");
        return dish;
    }
```

`change`, `remove`, `restock` and `restockMany` get the same line: `cache.changed("menu");`, right after the repository has done its work. `PhotoService` and `PhotoJob` change dishes, too. Give both a `Cache` in the constructor, and the same line at the end of `setPhoto` and after `swapPhoto`. The worker is another program, but it talks to the same Redis.

**An order doesn't raise the number.** It changes the portions, but at lunch there's an order every few seconds, and then the cache would always be empty. For portions, 11 seconds are fine, as we said in the last lesson.

**And if Redis is down when Mama changes a price?** Then nobody hears about it, and old copies may be shown for up to 11 seconds after Redis is back. That's why every copy still has an end. Never leave it out, even if you're sure that you invalidate everything.

## Seeing a generation bump
<!-- bite: 5829ab10-3c6d-4926-b672-10ec1e1f319d -->

![A timeline of two readers and one change. The first reader gets the price of 1,500 under the key menu:7:dish:1. Then Mama's change is committed in PostgreSQL, and after that the number goes from 7 to 8. The next reader asks for menu:8:dish:1, finds nothing, and loads the new price of 2,000. The old copy is never read again and ends by itself.](../../../images/sb8-generations.svg)

## Step 2: phones keep a copy, too
<!-- bite: f30e5967-468d-4f24-9162-aaac597604a9 -->

Redis saves the database some work. But each phone still sends a request, and gets the whole menu again. HTTP has something for both.

`shared/EtagConfig.java`:

```java
package com.mamaput.mamaput.shared;

import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.filter.ShallowEtagHeaderFilter;

@Configuration
public class EtagConfig {

    /** Only for the menu, because this filter keeps each whole answer in memory for a moment. */
    @Bean
    public FilterRegistrationBean<ShallowEtagHeaderFilter> etagFilter() {
        FilterRegistrationBean<ShallowEtagHeaderFilter> filter =
                new FilterRegistrationBean<>(new ShallowEtagHeaderFilter());
        filter.addUrlPatterns("/menu/*", "/v1/menu/*", "/v2/menu/*");
        filter.setOrder(8);
        return filter;
    }
}
```

The filter comes with Spring. It takes the finished answer, makes a fingerprint, and compares it with the one that the phone sent in `If-None-Match`. If they're equal, it sends `304` and no body. We still do all the work for the answer, so this saves the phone's data, not our time.

`menu/MenuCopies.java` decides who may keep what:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.auth.AuthenticateFilter;
import com.mamaput.mamaput.shared.Envelope;
import org.springframework.core.MethodParameter;
import org.springframework.http.MediaType;
import org.springframework.http.converter.HttpMessageConverter;
import org.springframework.http.server.ServerHttpRequest;
import org.springframework.http.server.ServerHttpResponse;
import org.springframework.http.server.ServletServerHttpRequest;
import org.springframework.http.server.ServletServerHttpResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.servlet.mvc.method.annotation.ResponseBodyAdvice;

/** Says who may keep a copy of the menu, and for how long. Errors don't come through here. */
@RestControllerAdvice(basePackageClasses = MenuController.class)
public class MenuCopies implements ResponseBodyAdvice<Envelope<?>> {

    @Override
    public boolean supports(MethodParameter method, Class<? extends HttpMessageConverter<?>> converter) {
        return method.hasMethodAnnotation(GetMapping.class);
    }

    @Override
    public Envelope<?> beforeBodyWrite(Envelope<?> body, MethodParameter method, MediaType type,
                                       Class<? extends HttpMessageConverter<?>> converter,
                                       ServerHttpRequest request, ServerHttpResponse response) {
        boolean loggedIn = ((ServletServerHttpRequest) request).getServletRequest()
                .getAttribute(AuthenticateFilter.CURRENT_USER) != null;
        var answer = ((ServletServerHttpResponse) response).getServletResponse();
        answer.setHeader("Cache-Control", loggedIn ? "private, no-cache" : "public, max-age=10");
        answer.addHeader("Vary", "Authorization");
        return body;
    }
}
```

1. **`public, max-age=10`**: Everybody may keep it for 10 seconds, and doesn't even ask us in that time.
2. **`private, no-cache`**: Only your own phone may keep it, and it has to ask each time whether it's still right. (`no-cache` is a bad name. It means "ask first". "Don't keep it" is `no-store`.) The staff sees the portions, so their answer must not be kept by a program in the middle.
3. **`Vary: Authorization`**: Without it, this could happen: Tunde opens the menu, logs in, and opens it again. The phone sees the same address, takes the copy from before, and there are no portions.

Everything else still says `no-store`. We wrote that into `SecurityHeadersFilter` in Security 1, for every answer, and only the menu changes it. A forgotten route is then slow, but it isn't a leak. Errors keep their `no-store`, too, because they don't come from a method with `@GetMapping`.

**A trap we found by trying.** We started the app twice and asked both for the menu. After a restart, the same menu had a different `ETag`. The reason is `Map.of(…)` in the `meta` of a list: Java puts such a map in a new random order each time the program starts. The numbers were the same, but once `"page"` came first, and once `"total"`. One line in `application.properties` sorts them:

```properties
spring.jackson.serialization.order-map-entries-by-keys=true
```

## Seeing an ETag revalidation
<!-- bite: 5617ac31-1f56-4bf0-9b74-dadcc13b6529 -->

![A phone asks for the menu four times. The first time it gets everything, with a fingerprint and the permission to keep it for 10 seconds. Within these 10 seconds it doesn't ask at all. After that it asks with the fingerprint, and gets a 304 without a body. Then a price changes, the fingerprint is different, and it gets the whole menu again with a 200.](../../../images/sb8-etag.svg)

## Step 3: count wrong passwords together
<!-- bite: d8303a7e-c273-485c-9b28-0feca2b616fa -->

In Security 1 we allowed five wrong passwords for each email in 15 minutes. The counters live in the memory of the app. Start the app three times, and somebody gets 15 guesses. Restart it, and they start again.

So the counters have to be in one place. Where?

| Place | Good | Not so good |
|---|---|---|
| Our cache Redis | Very fast | When it's full, it throws keys away. A lost counter means five new guesses. |
| PostgreSQL | It's there already. Without it nobody can log in anyway. | Every guess writes to the disk |
| **A second Redis that throws nothing away** | Very fast, even if we count every request one day | One more program to run, and it can be down |

We take the second Redis. Many big companies count their limits like this, so it's worth knowing how. Start it in its own terminal and its own folder:

```bash
redis-server --port 6381 --maxmemory 128mb --maxmemory-policy noeviction --appendonly yes
```

1. **`noeviction`**: When it's full, it answers with an error. It never deletes a counter in silence.
2. **`--appendonly yes`**: It writes every change to a file, so the counters are still there after a restart. In a crash, about the last second can be lost.

In `application.properties`:

```properties
mama.put.limits-redis-url=${LIMITS_REDIS_URL:redis://localhost:6381}
```

And in the one for the tests, `src/test/resources/config/application.properties`, an address without a Redis:

```properties
mama.put.limits-redis-url=redis://localhost:1
```

**PostgreSQL would be simpler, and for Mama Put it's enough.** Logins are rare, and hashing makes them slow anyway, so one more millisecond doesn't matter. There's no new program, and nothing new that can be down. You'd have a table `buckets` with a `key` and a `full_at`, and one statement does everything: `INSERT … ON CONFLICT (key) DO UPDATE … WHERE … RETURNING`. It only writes if there's a token left. If no row comes back, the guess is refused. Take Redis when you count *every* request, or have very many users. If you have neither, choose PostgreSQL without a bad feeling.

And the general limit, 600 requests for each address? It stays in memory. It protects *this* copy of the app from too much work, and three copies can do three times as much.

**We don't count tokens.** We only write down **when the bucket will be full again**. Five tokens in 15 minutes means that each one takes 3 minutes to come back. So every guess moves that moment 3 minutes away, and it may be 15 minutes away at most:

| Time | What happens | Full again at |
|---|---|---|
| 12:00 | 1st guess | 12:03 |
| 12:00 | 2nd to 5th guess | 12:15 |
| 12:00 | 6th guess: it would be 12:18, more than 15 minutes away | **refused**, still 12:15 |
| 12:03 | Another guess: 12:18 is 15 minutes away | 12:18 |

`shared/Buckets.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Duration;

/** One bucket for each key, such as an address or an email. An empty one is full again after one window. */
public interface Buckets {

    /** Takes one token, if there is one. */
    TokenBucket.Take take(String key, int capacity, Duration window);

    /** Puts one token back. */
    void giveBack(String key, int capacity, Duration window);
}
```

`shared/RedisBuckets.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.DisposableBean;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.connection.lettuce.LettuceClientConfiguration;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.RedisScript;
import org.springframework.stereotype.Component;

/**
 * Buckets that all copies of the app share, in a Redis that never throws a key away. We don't count tokens.
 * We write down when the bucket will be full: each token moves that moment a step away, one window at most.
 */
@Component
@Profile("postgres")
public class RedisBuckets implements Buckets, DisposableBean {

    private static final Logger LOG = LoggerFactory.getLogger(RedisBuckets.class);

    /** Answers with two numbers: allowed (1 or 0), and the tokens left or the milliseconds to wait. */
    private static final RedisScript<List> TAKE = RedisScript.of("""
            local time = redis.call('TIME')
            local now = time[1] * 1000 + math.floor(time[2] / 1000)
            local window, step = tonumber(ARGV[1]), tonumber(ARGV[2])
            local fullAt = math.max(tonumber(redis.call('GET', KEYS[1]) or 0), now) + step
            if fullAt > now + window then
                return {0, fullAt - now - window}
            end
            redis.call('SET', KEYS[1], fullAt, 'PXAT', fullAt)
            return {1, math.floor((now + window - fullAt) / step)}
            """, List.class);

    private static final RedisScript<Long> GIVE_BACK = RedisScript.of("""
            if redis.call('EXISTS', KEYS[1]) == 0 then
                return 0
            end
            return redis.call('PEXPIREAT', KEYS[1], redis.call('DECRBY', KEYS[1], ARGV[1]))
            """, Long.class);

    private final LettuceConnectionFactory connection;
    private final StringRedisTemplate redis;
    private final TokenBuckets own = new TokenBuckets();   // what this copy of the app has allowed

    public RedisBuckets(@Value("${mama.put.limits-redis-url}") String url) {
        connection = new LettuceConnectionFactory(LettuceConnectionFactory.createRedisConfiguration(url),
                LettuceClientConfiguration.builder().commandTimeout(Duration.ofMillis(200)).build());
        connection.afterPropertiesSet();
        connection.start();
        redis = new StringRedisTemplate(connection);
    }

    @Override
    public TokenBucket.Take take(String key, int capacity, Duration window) {
        TokenBucket.Take here = own.take(key, capacity, window);
        if (!here.allowed()) {
            return here;
        }
        List<?> answer;
        try {
            answer = redis.execute(TAKE, List.of(key), millis(window), step(capacity, window));
        } catch (DataAccessException ex) {
            LOG.warn("the limits Redis can't count: {}. This copy counts alone.", ex.getClass().getSimpleName());
            return here;
        }
        long number = (Long) answer.get(1);
        if ((Long) answer.get(0) == 1) {
            return new TokenBucket.Take(true, (int) number, 0);
        }
        own.giveBack(key, capacity, window);   // nobody used it
        return new TokenBucket.Take(false, 0, Math.ceilDiv(number, 1000L));
    }

    @Override
    public void giveBack(String key, int capacity, Duration window) {
        own.giveBack(key, capacity, window);
        try {
            redis.execute(GIVE_BACK, List.of(key), step(capacity, window));
        } catch (DataAccessException ex) {
            LOG.warn("the limits Redis can't give back: {}", ex.getClass().getSimpleName());
        }
    }

    private static String millis(Duration window) {
        return String.valueOf(window.toMillis());
    }

    private static String step(int capacity, Duration window) {
        return String.valueOf(window.toMillis() / capacity);
    }

    @Override
    public void destroy() {
        connection.destroy();
    }
}
```

The text in `TAKE` is a small program in **Lua**, a simple language that Redis understands. `KEYS[1]` is the key, and `ARGV` holds the window and the step in milliseconds.

1. **It checks and writes in one step.** Redis runs one script at a time, from the beginning to the end. If we read first and wrote afterwards, twenty guesses at once would all read "still one left".
2. **It uses Redis's own clock**, `TIME`. Three computers never agree completely on the time. Now they don't have to.
3. **`PXAT` deletes the key at the moment when the bucket is full.** A full bucket is the same as no bucket. So the emails that people tried disappear by themselves, too.

**And when this Redis is down?** There are three answers:

| We could | Then |
|---|---|
| refuse all logins | Nobody can work, because a helper program is down |
| let everybody guess | The limit is gone, and somebody may be waiting for just that |
| **count in our own memory** | Each copy still allows only 5 |

We take the third one. That's why each copy *always* counts in `own` as well, and not only when Redis is down. So it already knows what it has allowed when the trouble starts. If three copies run without Redis, somebody can get up to 15 guesses, as in Security 1. That's worse than 5, but it's still a limit. A full Redis answers with an error, and we treat it the same way.

There's a price: while Redis is down, each question to it may wait 200 milliseconds, so logins get slower.

`shared/TokenBuckets.java` keeps its buckets in memory, and now has the same methods:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/** Buckets in the memory of this one program. */
@Component
@Profile("!postgres")
public class TokenBuckets implements Buckets {

    private static final long TIDY_EVERY_MILLIS = 60_000;

    private final Map<String, TokenBucket> buckets = new ConcurrentHashMap<>();
    private final Clock clock;
    private volatile long tidiedAt;

    public TokenBuckets() {
        this(Clock.systemUTC());
    }

    TokenBuckets(Clock clock) {
        this.clock = clock;
        this.tidiedAt = clock.millis();
    }

    @Override
    public TokenBucket.Take take(String key, int capacity, Duration window) {
        return of(key, capacity, window).take();
    }

    @Override
    public void giveBack(String key, int capacity, Duration window) {
        of(key, capacity, window).giveBack();
    }

    private TokenBucket of(String key, int capacity, Duration window) {
        long now = clock.millis();
        if (now - tidiedAt >= TIDY_EVERY_MILLIS) {
            tidiedAt = now;
            buckets.values().removeIf(TokenBucket::isFull);   // a full bucket is the same as a new one
        }
        return buckets.computeIfAbsent(key, k -> new TokenBucket(capacity, window, clock));
    }

    int size() {
        return buckets.size();
    }
}
```

`shared/RateLimitFilter.java` makes its own `TokenBuckets`:

```java
    private static final Duration WINDOW = Duration.ofMinutes(15);

    private final int limit;
    private final TokenBuckets callers = new TokenBuckets();   // this limit protects this copy of the app
    private final HandlerExceptionResolver errors;

    public RateLimitFilter(@Value("${mama.put.requests-per-address}") int limit,
```

```java
        TokenBucket.Take take = callers.take(request.getRemoteAddr(), limit, WINDOW);
```

`auth/PasswordLimits.java` gets whichever `Buckets` there are:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.TokenBucket;
import com.mamaput.mamaput.shared.Buckets;
import com.mamaput.mamaput.shared.TooManyRequestsException;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class PasswordLimits {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private static final int GUESSES = 5;

    private final int perAddress;
    private final Buckets buckets;

    public PasswordLimits(@Value("${mama.put.passwords-per-address}") int perAddress, Buckets buckets) {
        this.perAddress = perAddress;
        this.buckets = buckets;
    }

    /** Every login and sign-up counts, because each one makes us hash a password. */
    public void countAttempt(String address) {
        take("address:" + address, perAddress, "Too many logins from your network. Wait a little and try again.");
    }

    /** Call this before checking the password, so guesses that arrive together are all counted. */
    public void countGuess(String email) {
        take("guess:" + email, GUESSES, "Too many wrong passwords. Wait a little and try again.");
    }

    /** The guess was right, or we never checked it. */
    public void forgetGuess(String email) {
        buckets.giveBack("guess:" + email, GUESSES, WINDOW);
    }

    private void take(String key, int capacity, String message) {
        TokenBucket.Take take = buckets.take(key, capacity, WINDOW);
        if (!take.allowed()) {
            throw new TooManyRequestsException(message, take.retryAfterSeconds());
        }
    }
}
```

![Three copies of the app and a second Redis, only for limits. A guesser sends wrong passwords for Ada's email to all three. Each copy asks the same key, which says when the bucket will be full again. Five guesses are allowed in total, and the sixth is refused, no matter which copy gets it. If that Redis is down, each copy counts alone, up to five.](../../../images/sb8-shared-limits.svg)

## Step 4: the tests
<!-- bite: 019833da-4cb1-4f21-b858-2c99d2d95608 -->

`shared/RedisBucketsTest.java` needs the Redis from step 3:

```java
package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;

/** Two copies of the app and one Redis for the limits. */
class RedisBucketsTest {

    private static final Duration WINDOW = Duration.ofMinutes(15);
    private static final String REDIS = System.getenv().getOrDefault("TEST_LIMITS_REDIS_URL", "redis://localhost:6381");

    private final String ada = "guess:ada-" + UUID.randomUUID();
    private final RedisBuckets first = new RedisBuckets(REDIS);
    private final RedisBuckets second = new RedisBuckets(REDIS);
    private final LettuceConnectionFactory connection =
            new LettuceConnectionFactory(LettuceConnectionFactory.createRedisConfiguration(REDIS));
    private final StringRedisTemplate redis = new StringRedisTemplate();

    RedisBucketsTest() {
        connection.afterPropertiesSet();
        connection.start();
        redis.setConnectionFactory(connection);
        redis.afterPropertiesSet();
    }

    @AfterEach
    void cleanUp() {
        redis.delete(ada);
        first.destroy();
        second.destroy();
        connection.destroy();
    }

    private TokenBucket.Take take(Buckets copy) {
        return copy.take(ada, 5, WINDOW);
    }

    /** We can't move Redis's clock. So we move the moment that it wrote down. */
    private void forward(int seconds) {
        long fullAt = redis.opsForValue().decrement(ada, seconds * 1000L);
        redis.expireAt(ada, Instant.ofEpochMilli(fullAt));
    }

    @Test
    void theSixthMustWaitThreeMinutes() {
        for (int left = 4; left >= 0; left--) {
            assertEquals(new TokenBucket.Take(true, left, 0), take(left % 2 == 0 ? first : second));
        }
        TokenBucket.Take sixth = take(second);
        assertFalse(sixth.allowed());
        assertTrue(sixth.retryAfterSeconds() > 170 && sixth.retryAfterSeconds() <= 180, sixth.toString());
        long millis = redis.getExpire(ada, TimeUnit.MILLISECONDS) - Duration.ofMinutes(12).toMillis();
        assertTrue(sixth.retryAfterSeconds() * 1000 >= millis, "too early: " + sixth + ", but it needs " + millis + " ms");
        forward(170);
        assertFalse(take(second).allowed());
        forward(10);
        assertTrue(take(second).allowed());
        assertFalse(take(second).allowed());
    }

    @Test
    void fortyAtOnceGetFiveTokens() throws Exception {
        List<Future<TokenBucket.Take>> takes = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 40; i++) {
                Buckets copy = i % 2 == 0 ? first : second;
                takes.add(threads.submit(() -> take(copy)));
            }
        }
        int allowed = 0;
        for (Future<TokenBucket.Take> take : takes) {
            allowed += take.get().allowed() ? 1 : 0;
        }
        assertEquals(5, allowed);
    }

    @Test
    void neverHoldsMoreThanFive() {
        take(first);
        first.giveBack(ada, 5, WINDOW);
        first.giveBack(ada, 5, WINDOW);
        for (int i = 0; i < 5; i++) {
            assertTrue(take(second).allowed());
        }
        assertFalse(take(second).allowed());
        second.giveBack(ada, 5, WINDOW);
        assertTrue(take(second).allowed());
    }

    @Test
    void aFullBucketDisappearsByItself() {
        take(first);
        long millis = redis.getExpire(ada, TimeUnit.MILLISECONDS);
        assertTrue(millis > 170_000 && millis <= 180_000, "full again in " + millis + " ms");
        first.giveBack(ada, 5, WINDOW);
        assertFalse(redis.hasKey(ada));
    }

    @Test
    void whenRedisForgetsThisCopyStillRemembers() {
        for (int i = 0; i < 5; i++) {
            assertTrue(take(first).allowed());
        }
        redis.delete(ada);   // somebody started it again, and it was empty
        assertFalse(take(first).allowed());
    }

    @Test
    void aRefusedGuessCostsNothingHere() {
        for (int i = 0; i < 5; i++) {
            take(second);
        }
        for (int i = 0; i < 9; i++) {
            assertFalse(take(first).allowed());
        }
        redis.delete(ada);
        assertTrue(take(first).allowed());
    }

    @Test
    void withoutRedisEachCopyCountsAlone() {
        RedisBuckets alone = new RedisBuckets("redis://localhost:1");
        try {
            for (int i = 0; i < 5; i++) {
                assertTrue(take(alone).allowed());
            }
            assertFalse(take(alone).allowed());
            alone.giveBack(ada, 5, WINDOW);
            assertTrue(take(alone).allowed());
        } finally {
            alone.destroy();
        }
    }
}
```

`shared/RedisCacheTest.java` uses `get` with a group now. Replace the line with `key`, and clean up more:

```java
    private final String group = "test-" + UUID.randomUUID();

    private final AtomicInteger loads = new AtomicInteger();
```

```java
    private String key(int generation) {
        return group + ":" + generation + ":numbers";
    }
```

```java
    @AfterEach
    void cleanUp() {
        redis.delete(List.of(key(0), key(1), "gen:" + group));
        connections.forEach(LettuceConnectionFactory::destroy);
    }
```

Each `get(key, …)` becomes `get(group, "numbers", …)`, and where the test looks into Redis itself, it uses `key(0)`. Three tests are new:

```java
    @Test
    void afterAChangeNobodyGetsTheOldCopy() {
        assertEquals(List.of(1), get(cache));
        new RedisCache(redis, new JsonMapper()).changed(group);   // another copy of the app changed something
        assertEquals(List.of(2), get(cache));
        assertEquals(List.of(2), get(cache));
    }
```

```java
    @Test
    void aSlowReaderCannotBringTheOldAnswerBack() {
        cache.get(group, "numbers", Duration.ofSeconds(10), NUMBERS, () -> {
            cache.changed(group);   // the change comes while we're still reading the old rows
            return List.of(loads.incrementAndGet());
        });
        assertEquals(List.of(2), get(cache));
    }
```

```java
    @Test
    void theChangeCountsWhenTheTransactionEnds() {
        get(cache);
        TransactionSynchronizationManager.initSynchronization();
        try {
            cache.changed(group);
            assertEquals(List.of(1), get(cache));   // for the others, nothing has changed yet
            TransactionSynchronizationManager.getSynchronizations().forEach(TransactionSynchronization::afterCommit);
        } finally {
            TransactionSynchronizationManager.clearSynchronization();
        }
        assertEquals(List.of(2), get(cache));
    }
```

In `menu/MenuServiceTest.java` the cache forgets when somebody says so, and a new test checks everyone who has to say it:

```java
    /** Forgets only when somebody says that something changed. */
    private static class PatientCache implements Cache {
        private final Map<String, Object> copies = new HashMap<>();

        @Override
        @SuppressWarnings("unchecked")
        public <T> T get(String group, String key, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
            return (T) copies.computeIfAbsent(key, missing -> load.get());
        }

        @Override
        public void changed(String group) {
            copies.clear();
        }
    }
```

```java
    @Test
    void everyChangeShowsAtOnce() {
        PatientCache cache = new PatientCache();
        MenuService service = new MenuService(new InMemoryMenuRepository(), cache);
        long id = service.add(new NewDish("Cache test rice", 1500, 20)).id();
        Map<String, Runnable> changes = Map.of(
                "add", () -> service.add(new NewDish("Cache test beans", 900, 5)),
                "change", () -> service.change(id, new DishChanges(null, 2000, null, null)),
                "restock", () -> service.restock(id, 5),
                "restock many", () -> service.restockMany(List.of(new RestockItem(id, 5))),
                "remove", () -> service.remove(id));
        for (String name : List.of("add", "change", "restock", "restock many", "remove")) {
            service.show(1);
            assertEquals(1, cache.copies.size());
            changes.get(name).run();
            assertEquals(0, cache.copies.size(), name);
        }
    }
```

In `menu/MenuControllerTest.java`, change the import to `@Import({Policy.class, EtagConfig.class})`, and add:

```java
    private void oneDish() {
        when(menuService.list(any(ListMenuQuery.class))).thenReturn(
                new Page<>(List.of(new Dish(1, "Jollof rice", 1500, true, 40, null)), 1));
    }
```

```java
    @Test
    void aPhoneThatHasTheMenuGetsNothingButYes() throws Exception {
        oneDish();
        String etag = mockMvc.perform(get("/menu"))
                .andExpect(header().string("Cache-Control", "public, max-age=10"))
                .andExpect(header().stringValues("Vary", hasItem("Authorization")))
                .andReturn().getResponse().getHeader("ETag");
        mockMvc.perform(get("/menu").header("If-None-Match", etag))
                .andExpect(status().isNotModified())
                .andExpect(content().string(""));

        when(menuService.list(any(ListMenuQuery.class))).thenReturn(
                new Page<>(List.of(new Dish(1, "Jollof rice", 2000, true, 40, null)), 1));
        mockMvc.perform(get("/menu").header("If-None-Match", etag))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].priceNaira").value(2000));
    }
```

```java
    /** Two copies of the app must write the same menu in the same way, or their ETags are different. */
    @Test
    void theOrderIsAlwaysTheSame() throws Exception {
        oneDish();
        mockMvc.perform(get("/menu")).andExpect(content().string(
                containsString("\"meta\":{\"limit\":20,\"page\":1,\"total\":1,\"totalPages\":1}")));
    }
```

```java
    @Test
    void whatTheStaffSeesStaysOnTheirOwnPhone() throws Exception {
        oneDish();
        when(accessTokens.verify("tundes-token")).thenReturn(new AuthUser(2, Role.STAFF));
        when(users.findById(2)).thenReturn(Optional.of(new User(2, "tunde@example.com", "Tunde", "x", Role.STAFF)));
        mockMvc.perform(get("/menu").header("Authorization", "Bearer tundes-token"))
                .andExpect(jsonPath("$.data[0].portionsLeft").value(40))
                .andExpect(header().string("Cache-Control", "private, no-cache"));
    }
```

```java
    @Test
    void nobodyKeepsAnError() throws Exception {
        when(menuService.show(999)).thenThrow(new DishNotFoundException(999));
        mockMvc.perform(get("/menu/999"))
                .andExpect(status().isNotFound())
                .andExpect(header().string("Cache-Control", "no-store"))
                .andExpect(header().doesNotExist("ETag"));
    }
```

Some old tests need a small change:

1. `LoginLimitTest` and `AuthServiceTest`: `new PasswordLimits(60, new TokenBuckets())`.
2. `TokenBucketTest`: `new TokenBuckets(clock)`, and `buckets.take("busy", 5, WINDOW)` instead of `buckets.of("busy").take()`. The last check becomes: one more `take` is allowed, and the one after it isn't.
3. `PhotoServiceTest` and `PhotoJobTest`: give them this cache, and check at the end of the first test that saves a photo that `changed` is `List.of("menu")`:

```java
    private final List<String> changed = new ArrayList<>();
    private final Cache cache = new NoCache() {
        @Override
        public void changed(String group) {
            changed.add(group);
        }
    };
```

## Trying it
<!-- bite: 16e61906-a437-4c71-be1b-2fbb95cd0ad2 -->

We started the app twice, with one PostgreSQL and two Valkeys: one for copies, one for limits. Both showed jollof for 1,500. Then the staff changed the price through the first copy. The very next answer of *both* said 2,000. In the first Valkey there were two generations:

```text
menu:0:dish:1
gen:menu
menu:1:dish:1
```

Then we asked like a phone:

```bash
curl -i http://localhost:8080/menu
curl -i http://localhost:8080/menu -H 'If-None-Match: "06d4154d02771c10b2589525219d96478"'
```

```text
HTTP/1.1 200
Cache-Control: public, max-age=10
Vary: Authorization
ETag: "06d4154d02771c10b2589525219d96478"
Content-Length: 277

HTTP/1.1 304
Cache-Control: public, max-age=10
```

(We left out the other headers.) With three dishes, the second answer saves 277 bytes, and the headers alone have more than 600. For a real menu with a hundred dishes it's worth much more.

Last, twelve wrong passwords for Ada, in turn to the first and the second copy:

```text
the last lesson:  401 401 401 401 401 401 401 401 401 401 429 429
this lesson:      401 401 401 401 401 429 429 429 429 429 429 429
```

Then we restarted the second copy and tried once more. In the last lesson that gave another guess (`401`). Now it's still `429`, with `Retry-After: 171`. We restarted the Redis with the limits, too, and Ada's key was still there.

At last we stopped that Redis, and sent twelve wrong passwords for Bola:

```text
no limits Redis:  401 401 401 401 401 401 401 401 401 401 429 429
```

Each copy allowed five and then stopped. Logins were slower, about half a second each. The log said:

```text
WARN … RedisBuckets : the limits Redis can't count: QueryTimeoutException. This copy counts alone.
```

## The Java in this lesson
<!-- bite: 462d226e-9f11-45e4-81e4-2b6107bdec33 -->

1. **`TransactionSynchronization`**: You give Spring a piece of work, and it does it at a certain point of the transaction. `afterCommit` runs only if the transaction really worked.
2. **`ResponseBodyAdvice<Envelope<?>>`**: Spring calls it for each answer, just before it's written. `supports` says for which methods. That's one place instead of nine controller methods.
3. **`new NoCache() { … }`**: An anonymous class. It's a `NoCache` with one method changed, just for this test.
4. **`Math.ceilDiv(number, 1000L)`**: Divides and rounds *up*. 179,001 milliseconds become 180 seconds. If we rounded down, the phone would come back too early.
5. **`DisposableBean`**: Spring calls `destroy` when the app stops, so we close our connection there. Spring Boot makes only one Redis connection by itself, the one for the cache. This second one is ours, so we open and close it.

## Your project so far
<!-- bite: 83bd8c76-5a5d-4aad-9586-d23534e7e604 -->

```text
mama-put/src/
├── main/
│   ├── java/com/mamaput/mamaput/
│   │   ├── auth/PasswordLimits.java              ← asks the shared Buckets
│   │   ├── menu/
│   │   │   ├── MenuCopies.java                   ← NEW: who may keep the menu
│   │   │   └── MenuService · PhotoService · PhotoJob   ← + cache.changed("menu")
│   │   └── shared/
│   │       ├── Cache · RedisCache · NoCache      ← + groups and generations
│   │       ├── EtagConfig.java                   ← NEW
│   │       ├── Buckets · RedisBuckets            ← NEW
│   │       └── TokenBuckets · RateLimitFilter    ← changed
│   └── resources/
│       └── application.properties                ← + sorted maps, the limits Redis
└── test/java/com/mamaput/mamaput/
    ├── shared/RedisBucketsTest.java              ← NEW
    └── eight tests that already existed          ← changed
```

## Common pitfalls
<!-- bite: bccd9b0c-6990-4c12-8a69-39ce9ec70fed -->

1. **Telling the cache before the commit.** The old data gets the new number, and nobody will correct it.
2. **No end, because "we invalidate everything".** One forgotten place, and the copy is wrong for good.
3. **`public` for something personal.** A program between you and the phone gives Ada's orders to Bola. `no-store` for everything, and exceptions one by one.
4. **Forgetting `Vary`.** Whatever changes the answer belongs in there.
5. **Counters in a Redis that throws keys away.** For a copy that's fine. For a limit it's a gift.
6. **Reading a counter first and writing it later.** Do both in one step: one script in Redis, or one statement in PostgreSQL.
7. **No plan for the day when the limits Redis is down.** Decide it now, or an outage decides it for you.

## Check your understanding
<!-- bite: 47a76bee-eddb-4d3a-8957-8edcf77256b4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5434ef27" -->
   Mama changes the price of jollof. Which keys do we delete in Redis?

   - [x] None. The number goes up, and nobody asks for the old keys any more
   - [ ] Every key that starts with `menu:`
   - [ ] Only the one of jollof
   - [ ] All of them

   <details><summary>Answer</summary>

   None. They end by themselves after 11 seconds at most.

   </details>

2. <!-- q: open id="e1e61d1b" -->
   Why do we raise the number *after* the change is in PostgreSQL, and not before?

   <details><summary>Answer</summary>

   Otherwise somebody could come in between. They'd find nothing under the new number, load the *old* price, and save it under the new number.

   </details>

3. <!-- q: exact id="f985a73d" answer="304" -->
   A phone sends the current fingerprint in `If-None-Match`. Which status does it get?

   <details><summary>Answer</summary>

   **304**, and no body. It shows its own copy.

   </details>

4. <!-- q: mcq id="aba0d9aa" -->
   Which `Cache-Control` belongs on Ada's list of orders?

   - [x] `no-store`
   - [ ] `public, max-age=60`
   - [ ] `public, max-age=10`
   - [ ] None. Phones know what to do

   <details><summary>Answer</summary>

   `no-store`. On a shared computer in a cyber café, the next person shouldn't find it.

   </details>

5. <!-- q: exact id="f0e83483" answer="5" -->
   The app runs three times. Somebody sends 4 wrong passwords for Ada to each copy, all within one second. How many are checked?

   <details><summary>Answer</summary>

   **5**. All three ask the same key. With the counters in memory it would have been all 12.

   </details>

6. <!-- q: exact id="0125cfa6" answer="90" -->
   A bucket for 5 guesses in 15 minutes is empty. How many seconds must Ada still wait, if she comes back after 90 seconds?

   <details><summary>Answer</summary>

   One token needs 900 ÷ 5 = 180 seconds. 180 − 90 = **90**.

   </details>

7. <!-- q: open id="ad75ba72" -->
   Why do all copies share the limit for passwords, but not the limit for all requests?

   <details><summary>Answer</summary>

   The first one protects Ada's account, and for her it doesn't matter which copy of the app gets the guess. The second one protects one copy of the app from too much work, so each copy can count for itself.

   </details>

## Practice
<!-- bite: 70941827-f644-45bc-83b8-959ade1036c8 -->

1. Take the `if` out of `changed`, so that it always raises the number at once. Which test fails? Put it back.
2. Open the menu in your browser with the developer tools open, and look at the network tab. Reload after 15 seconds. Which status do you see?
3. Guess wrong six times, and then ask the Redis with the limits: `redis-cli -p 6381 keys '*'`, and `redis-cli -p 6381 pttl …` for each key. Why does the key for your address have a different time?

**Done when** a new price shows at once on two copies of the app, a phone gets a `304`, and a restart doesn't give anybody new guesses.

## Before moving on
<!-- bite: 43be1772-0d67-4e0e-bba9-0e687489bfa3 -->

The cache is honest now. A change shows at once on our side, and after 10 seconds at the latest on the phones.

Mama wants to send a text message to her customers: "Friday special! Look:" and then a link. The link is 90 letters long, and a message has only 160. And she'd like to know how many people click.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/048-short-links-1|Short Links 1]]. We make long addresses short.

## Related
<!-- bite: c1a01b0a-c8dd-43f9-b495-945d45331d32 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Previous: Caching with Redis 1]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]]: how a token bucket works

## About this lesson
<!-- bite: 5016fb02-da6f-414c-86f3-29a106742904 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey 9.0.9. We used Valkey for everything, and didn't try Redis itself. All tests pass. For "Trying it", two copies of the app ran on one laptop, and `curl` played the phone. We didn't try a real browser, a real phone, or a program that keeps copies in the middle. The Redis with the limits was also started again, stopped and full. The PostgreSQL way for the limits isn't printed here, but an earlier version of this lesson used it, and it passed the same kind of tests. We broke the caching rules on purpose seven times (a change that tells nobody, a photo that tells nobody, an upload that tells nobody, telling before the commit, reading the number after loading, a public copy for the staff, no `Vary`) and the limits ten times (among them a sixth guess, reading first and writing later, saved-up tokens, a key without an end, no limit without Redis, a waiting time that's rounded down). In the end the tests noticed each one. For the two about photos and the rounding there was no check at first, so we wrote it.
- **Level:** Advanced. Lesson 47, part 2 of 2 on caching, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers generations, telling the cache after the commit, `Cache-Control`, `ETag` and `Vary`, and limits that several copies of the app share.
