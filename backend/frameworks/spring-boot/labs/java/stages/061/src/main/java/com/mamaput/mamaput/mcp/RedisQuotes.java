package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.SafeRedis;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;
import tools.jackson.databind.json.JsonMapper;

@Component
@Profile("postgres")
public class RedisQuotes implements Quotes {

    private final SafeRedis redis;
    private final JsonMapper json;

    public RedisQuotes(SafeRedis redis, JsonMapper json) {
        this.redis = redis;
        this.json = json;
    }

    @Override
    public void keep(long userId, Quote quote) {
        redis.commands().opsForValue().set(key(userId, quote.id()), json.writeValueAsString(quote), GOOD_FOR);
    }

    @Override
    public Optional<Quote> find(long userId, String quoteId) {
        return Optional.ofNullable(redis.commands().opsForValue().get(key(userId, quoteId)))
                .map(text -> json.readValue(text, Quote.class));
    }

    @Override
    public void forget(long userId, String quoteId) {
        redis.commands().delete(key(userId, quoteId));
    }

    private static String key(long userId, String quoteId) {
        return "quote:" + userId + ":" + quoteId;
    }
}
