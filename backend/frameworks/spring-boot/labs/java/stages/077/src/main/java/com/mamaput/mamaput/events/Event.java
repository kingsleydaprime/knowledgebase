package com.mamaput.mamaput.events;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.time.Instant;
import java.util.UUID;

/** Something that happened. Whoever wants to know about it listens. We don't know who that is. requestId is only for the logs. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record Event(UUID id, String type, int version, Instant occurredAt, String requestId, EventData data) { }
