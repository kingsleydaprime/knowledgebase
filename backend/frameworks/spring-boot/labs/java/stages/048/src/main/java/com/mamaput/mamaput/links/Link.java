package com.mamaput.mamaput.links;

import java.time.Instant;
import java.time.OffsetDateTime;

public record Link(String code, String url, OffsetDateTime createdAt,
                   OffsetDateTime expiresAt, OffsetDateTime disabledAt, long clicks) {

    public boolean hasEnded(Instant now) {
        return disabledAt != null || (expiresAt != null && !now.isBefore(expiresAt.toInstant()));
    }
}
