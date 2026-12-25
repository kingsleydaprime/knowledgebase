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
