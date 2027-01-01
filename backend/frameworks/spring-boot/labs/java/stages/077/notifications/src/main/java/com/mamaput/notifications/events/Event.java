package com.mamaput.notifications.events;

import java.time.Instant;
import java.util.Objects;
import java.util.UUID;
import tools.jackson.databind.JsonNode;

/** An event from another program. requestId is null in older events. The data stays as it is until we know that we understand it. */
public record Event(UUID id, String type, int version, Instant occurredAt, String requestId, JsonNode data) {

    /** Without these, we can't do anything with it. Without a requestId, we only log less. */
    public Event {
        Objects.requireNonNull(id, "id");
        Objects.requireNonNull(type, "type");
        Objects.requireNonNull(occurredAt, "occurredAt");
        Objects.requireNonNull(data, "data");
        if (version < 1) {
            throw new IllegalArgumentException("version");
        }
    }

    public boolean is(String type, int version) {
        return this.type.equals(type) && this.version == version;
    }
}
