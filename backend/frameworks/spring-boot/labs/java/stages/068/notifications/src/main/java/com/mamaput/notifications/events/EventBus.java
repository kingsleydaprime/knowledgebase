package com.mamaput.notifications.events;

import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** A wrong name must stop us at the start. Otherwise we would run, look well, and hear nothing. */
@Component
class EventBus {

    EventBus(@Value("${notifications.event-bus}") String name) {
        if (!Set.of("redis", "rabbitmq", "kafka").contains(name)) {
            throw new IllegalStateException("EVENT_BUS must be redis, rabbitmq or kafka, and not " + name);
        }
    }
}
