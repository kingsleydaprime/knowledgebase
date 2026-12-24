package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;

public record RefreshToken(long id, long userId, String tokenHash,
                           OffsetDateTime expiresAt, OffsetDateTime usedAt,
                           OffsetDateTime revokedAt) {
}
