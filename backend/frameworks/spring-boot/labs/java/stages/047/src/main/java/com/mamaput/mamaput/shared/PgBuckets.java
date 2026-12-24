package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

/**
 * Buckets that all copies of the app share. We don't count tokens. We write down when the bucket will be full:
 * each token we take moves that moment a step away, and it can be one window away at most.
 */
@Repository
@Profile("postgres")
public class PgBuckets implements Buckets {

    private final NamedParameterJdbcTemplate jdbc;

    public PgBuckets(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static Map<String, Object> params(String key, int capacity, Duration window) {
        return Map.of("key", key, "window", window.toMillis() / 1000.0,
                "step", window.toMillis() / 1000.0 / capacity);
    }

    @Override
    public TokenBucket.Take take(String key, int capacity, Duration window) {
        Map<String, Object> params = params(key, capacity, window);
        List<Double> left = jdbc.queryForList("""
                INSERT INTO buckets AS b (key, full_at)
                VALUES (:key, now() + make_interval(secs => :step))
                ON CONFLICT (key) DO UPDATE
                   SET full_at = greatest(b.full_at, now()) + make_interval(secs => :step)
                 WHERE greatest(b.full_at, now()) + make_interval(secs => :step)
                       <= now() + make_interval(secs => :window)
                RETURNING (:window - extract(epoch FROM full_at - now())) / :step
                """, params, Double.class);
        if (!left.isEmpty()) {
            return new TokenBucket.Take(true, left.getFirst().intValue(), 0);
        }
        List<Double> wait = jdbc.queryForList("""
                SELECT extract(epoch FROM full_at - now()) + :step - :window FROM buckets WHERE key = :key
                """, params, Double.class);
        return new TokenBucket.Take(false, 0,
                wait.isEmpty() ? 1 : Math.max(1, (long) Math.ceil(wait.getFirst())));
    }

    @Override
    public void giveBack(String key, int capacity, Duration window) {
        jdbc.update("UPDATE buckets SET full_at = full_at - make_interval(secs => :step) WHERE key = :key",
                params(key, capacity, window));
    }

    @Override
    public int forgetFull() {
        return jdbc.update("DELETE FROM buckets WHERE full_at <= now()", Map.of());
    }
}
