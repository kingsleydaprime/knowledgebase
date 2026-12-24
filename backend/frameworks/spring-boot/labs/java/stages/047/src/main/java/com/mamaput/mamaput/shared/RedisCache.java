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
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;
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
    public <T> T get(String group, String name, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
        String key = group + ":" + generation(group) + ":" + name;   // before we load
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

    private String generation(String group) {
        String number = ask("read gen:" + group, () -> redis.opsForValue().get("gen:" + group));
        return number == null ? "0" : number;
    }

    private void nextGeneration(String group) {
        ask("raise gen:" + group, () -> redis.opsForValue().increment("gen:" + group));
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
