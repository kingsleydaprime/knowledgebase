package com.mamaput.mamaput.events;

import com.mamaput.mamaput.shared.SafeRedis;
import java.util.List;
import java.util.Map;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Profile;
import org.springframework.data.redis.connection.RedisStreamCommands.XAddOptions;
import org.springframework.stereotype.Component;

/** Puts events into a stream in Redis. It keeps the last 100,000, whether somebody has read them or not. */
@Component
@Profile("worker")
@ConditionalOnProperty(name = "mama.put.event-bus", havingValue = "redis")
public class RedisBus implements Bus {

    public static final String STREAM = "orders";

    private static final XAddOptions KEEP = XAddOptions.maxlen(100_000).approximateTrimming(true);

    private final SafeRedis redis;

    public RedisBus(SafeRedis redis) {
        this.redis = redis;
    }

    @Override
    public void carry(List<String> events) {
        for (String event : events) {
            redis.commands().opsForStream().add(STREAM, Map.of("event", event), KEEP);
        }
    }
}
