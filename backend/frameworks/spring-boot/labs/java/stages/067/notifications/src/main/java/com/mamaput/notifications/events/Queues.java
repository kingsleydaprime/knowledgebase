package com.mamaput.notifications.events;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import org.springframework.amqp.core.BindingBuilder;
import org.springframework.amqp.core.Declarable;
import org.springframework.amqp.core.Declarables;
import org.springframework.amqp.core.Queue;
import org.springframework.amqp.core.QueueBuilder;
import org.springframework.amqp.core.TopicExchange;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Our queues in RabbitMQ. Spring makes them when we connect. If they're there already, nothing happens. */
@Configuration
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
public class Queues {

    static final String EXCHANGE = "mama-put";
    static final String MAIN = "notifications";
    static final String DEAD = "notifications-dead";

    @Bean
    Declarables layout(@Value("${notifications.pauses}") List<Duration> pauses) {
        TopicExchange exchange = new TopicExchange(EXCHANGE);
        // If a message kills our program ten times, RabbitMQ itself puts it aside.
        Queue main = goesOnTo(DEAD, QueueBuilder.durable(MAIN).quorum().deliveryLimit(10));
        // For a person. They may look as often as they like, so there's no limit.
        Queue dead = QueueBuilder.durable(DEAD).quorum().deliveryLimit(-1).build();

        List<Declarable> all = new ArrayList<>(List.of(exchange, main, dead,
                BindingBuilder.bind(main).to(exchange).with("order.*")));
        for (Duration pause : pauses) {
            all.add(goesOnTo(MAIN, QueueBuilder.durable(waitingRoom(pause)).quorum().ttl((int) pause.toMillis())));
        }
        return new Declarables(all);
    }

    /** Nobody reads it. After the pause, RabbitMQ carries the message back. Like notifications-wait-10s. */
    static String waitingRoom(Duration pause) {
        return MAIN + "-wait-" + pause.toString().substring(2).toLowerCase();
    }

    /** What has to leave this queue goes to the next one, and it's only gone here when it's safe there. */
    private static Queue goesOnTo(String next, QueueBuilder queue) {
        return queue.deadLetterExchange("").deadLetterRoutingKey(next)
                .withArgument("x-dead-letter-strategy", "at-least-once")
                .overflow(QueueBuilder.Overflow.rejectPublish)   // at-least-once needs this
                .build();
    }
}
