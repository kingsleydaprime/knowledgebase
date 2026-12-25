package com.mamaput.mamaput.shared;

import io.lettuce.core.resource.ClientResources;
import io.lettuce.core.resource.Delay;
import java.time.Duration;
import org.springframework.beans.factory.DisposableBean;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.data.redis.connection.lettuce.LettuceClientConfiguration;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

/** The Redis that never throws a key away. The other one, for copies, belongs to RedisCache. */
@Component
@Profile("postgres")
public class SafeRedis implements DisposableBean {

    // When Redis is away, look for it every second. By itself, the client waits longer each time, up to 30 seconds.
    private final ClientResources resources =
            ClientResources.builder().reconnectDelay(Delay.constant(Duration.ofSeconds(1))).build();
    private final LettuceConnectionFactory connection;
    private final StringRedisTemplate commands;

    public SafeRedis(@Value("${mama.put.limits-redis-url}") String url) {
        connection = new LettuceConnectionFactory(LettuceConnectionFactory.createRedisConfiguration(url),
                LettuceClientConfiguration.builder().clientResources(resources)
                        .commandTimeout(Duration.ofMillis(200)).build());
        connection.afterPropertiesSet();
        connection.start();
        commands = new StringRedisTemplate(connection);
    }

    public LettuceConnectionFactory connection() {
        return connection;
    }

    public StringRedisTemplate commands() {
        return commands;
    }

    @Override
    public void destroy() {
        connection.destroy();
        resources.shutdown();
    }
}
