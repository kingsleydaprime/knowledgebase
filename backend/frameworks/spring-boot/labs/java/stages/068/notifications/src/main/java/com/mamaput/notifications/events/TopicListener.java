package com.mamaput.notifications.events;

import com.mamaput.notifications.messages.OrderMessages;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** The same work as the other two. Each partition is read by one thread, one event after the other. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "kafka")
public class TopicListener {

    private final EventReader reader;
    private final OrderMessages messages;

    public TopicListener(EventReader reader, OrderMessages messages) {
        this.reader = reader;
        this.messages = messages;
    }

    /** An exception goes to the error handler in Topics. */
    @KafkaListener(topics = "${notifications.topics}.orders", groupId = "notifications", concurrency = "6")
    public void take(String event) {
        messages.hear(reader.read(event));
    }
}
