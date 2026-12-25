package com.mamaput.mamaput.events;

import java.time.Instant;
import java.util.UUID;

/** Something that happened. Whoever wants to know about it listens. We don't know who that is. */
public record Event(UUID id, String type, int version, Instant occurredAt, EventData data) { }
