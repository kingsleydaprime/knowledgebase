package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.SafeRedis;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataAccessException;
import org.springframework.stereotype.Component;

@Component
@Profile("postgres")
public class RedisStreamTickets implements StreamTickets {

    private final SafeRedis redis;
    private final SecureRandom random = new SecureRandom();

    public RedisStreamTickets(SafeRedis redis) {
        this.redis = redis;
    }

    @Override
    public String give(long userId, String path) {
        byte[] bytes = new byte[24];
        random.nextBytes(bytes);
        String ticket = Base64.getUrlEncoder().encodeToString(bytes);
        try {
            redis.commands().opsForValue().set("ticket:" + ticket, userId + " " + path, GOOD_FOR);
        } catch (DataAccessException ex) {
            throw new NoTicketsException();
        }
        return ticket;
    }

    @Override
    public Optional<Long> take(String ticket, String path) {
        String found;
        try {
            found = redis.commands().opsForValue().getAndDelete("ticket:" + ticket);   // one step, so it works once
        } catch (DataAccessException ex) {
            throw new NoTicketsException();
        }
        if (found == null || !found.endsWith(" " + path)) {
            return Optional.empty();
        }
        return Optional.of(Long.valueOf(found.substring(0, found.indexOf(' '))));
    }
}
