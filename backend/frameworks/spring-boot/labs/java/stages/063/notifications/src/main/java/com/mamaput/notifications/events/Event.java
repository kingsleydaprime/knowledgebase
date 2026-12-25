package com.mamaput.notifications.events;

import java.time.Instant;
import java.util.UUID;
import tools.jackson.databind.JsonNode;

/** An event from another program. The data stays as it is until we know that we understand it. */
public record Event(UUID id, String type, int version, Instant occurredAt, JsonNode data) {

    public boolean is(String type, int version) {
        return this.type.equals(type) && this.version == version;
    }
}
