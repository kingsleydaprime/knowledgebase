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
