package com.mamaput.notifications.events;

import org.springframework.stereotype.Component;
import tools.jackson.databind.DeserializationFeature;
import tools.jackson.databind.ObjectReader;
import tools.jackson.databind.json.JsonMapper;

/** Reads events. A field that we don't know is fine. A field that we need and that isn't there is an error. */
@Component
public class EventReader {

    private final ObjectReader reader;

    public EventReader(JsonMapper json) {
        this.reader = json.reader()
                .without(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                .with(DeserializationFeature.FAIL_ON_MISSING_CREATOR_PROPERTIES);
    }

    public Event read(String text) {
        return reader.without(DeserializationFeature.FAIL_ON_MISSING_CREATOR_PROPERTIES)   // the Event looks for itself
                .forType(Event.class).readValue(text);
    }

    public <T> T dataOf(Event event, Class<T> type) {
        return reader.forType(type).readValue(event.data());
    }
}
