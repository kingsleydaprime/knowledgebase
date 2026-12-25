package com.mamaput.notifications.events;

import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import org.springframework.amqp.AmqpException;
import org.springframework.amqp.core.Message;
import org.springframework.amqp.core.MessageBuilder;
import org.springframework.amqp.rabbit.connection.CorrelationData;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

/** Puts a copy of a message into one of our own queues. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
class Post {

    static final String TRIES = "tries";
    static final String WHY = "why";

    private final RabbitTemplate rabbit;

    Post(RabbitTemplate rabbit) {
        this.rabbit = rabbit;
    }

    /** Comes back only when the copy is safe in the queue. An exception means: keep the old one. */
    void put(String queue, byte[] event, int tries, String why) {
        Message copy = MessageBuilder.withBody(event).setContentType("application/json")
                .setHeader(TRIES, tries).setHeader(WHY, why).build();
        CorrelationData answer = new CorrelationData();
        rabbit.send("", queue, copy, answer);   // "" goes straight to this queue, and to nobody else
        try {
            boolean safe = answer.getFuture().get(5, TimeUnit.SECONDS).ack();
            if (!safe || answer.getReturned() != null) {   // returned: there's no such queue
                throw new AmqpException("no place in " + queue);
            }
        } catch (ExecutionException | TimeoutException ex) {
            throw new AmqpException("no answer from " + queue, ex);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new AmqpException("we have to stop", ex);
        }
    }
}
