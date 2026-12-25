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
