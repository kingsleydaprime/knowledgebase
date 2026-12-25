package com.mamaput.mamaput.events;

import java.nio.charset.StandardCharsets;
import java.util.List;
import org.springframework.amqp.core.MessageBuilder;
import org.springframework.amqp.core.TopicExchange;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import tools.jackson.databind.json.JsonMapper;

/** Gives events to RabbitMQ. We don't know who gets them there. */
@Configuration
@Profile("worker")
@ConditionalOnProperty(name = "mama.put.event-bus", havingValue = "rabbitmq")
public class RabbitBus {

    public static final String EXCHANGE = "mama-put";

    /** Spring makes it when we connect. If it's there already, nothing happens. */
    @Bean
    TopicExchange mamaPut() {
        return new TopicExchange(EXCHANGE);
    }

    @Bean
    Bus bus(RabbitTemplate rabbit, JsonMapper json) {
        return events -> rabbit.invoke(channel -> {   // all on one channel, so they stay in order
            for (String event : events) {
                String type = json.readTree(event).get("type").asString();   // like order.paid
                channel.send(EXCHANGE, type, MessageBuilder.withBody(event.getBytes(StandardCharsets.UTF_8))
                        .setContentType("application/json").build());
            }
            channel.waitForConfirmsOrDie(5_000);   // until now, they may still be here, in our own memory
            return null;
        });
    }
}
