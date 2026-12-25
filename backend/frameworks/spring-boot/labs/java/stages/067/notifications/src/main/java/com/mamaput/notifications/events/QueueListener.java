package com.mamaput.notifications.events;

import com.mamaput.notifications.messages.OrderMessages;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.core.Message;
import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;

/** The same work as the Listener for Redis. RabbitMQ gives each message to one copy of this program. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
public class QueueListener {

    private static final Logger LOG = LoggerFactory.getLogger(QueueListener.class);

    private final EventReader reader;
    private final OrderMessages messages;
    private final Post post;
    private final List<Duration> pauses;
    private final int mostTries;

    public QueueListener(EventReader reader, OrderMessages messages, Post post,
                         @Value("${notifications.pauses}") List<Duration> pauses,
                         @Value("${notifications.most-queue-tries}") int mostTries) {
        this.reader = reader;
        this.messages = messages;
        this.post = post;
        this.pauses = pauses;
        this.mostTries = mostTries;
    }

    /** When this method ends well, Spring sends the ack. After an exception, the message comes back at once. */
    @RabbitListener(queues = Queues.MAIN)
    public void take(Message message) {
        byte[] event = message.getBody();
        int tries = 1 + (int) message.getMessageProperties().getHeaders().getOrDefault(Post.TRIES, 0);
        try {
            messages.hear(reader.read(new String(event, StandardCharsets.UTF_8)));
        } catch (JacksonException ex) {
            putAside(event, tries, "we can't read it: " + ex.getOriginalMessage());   // tomorrow we can't, either
        } catch (RuntimeException ex) {
            if (tries >= mostTries) {
                putAside(event, tries, "given up: " + ex);
            } else {
                Duration pause = pauses.get(Math.min(tries, pauses.size()) - 1);   // the last one again and again
                LOG.warn("try {} didn't work, the next one is in {} s: {}", tries, pause.toSeconds(), ex.toString());
                post.put(Queues.waitingRoom(pause), event, tries, ex.toString());
            }
        }
    }

    private void putAside(byte[] event, int tries, String why) {
        LOG.error("an event goes to {}: {}", Queues.DEAD, why);
        post.put(Queues.DEAD, event, tries, why);
    }
}
