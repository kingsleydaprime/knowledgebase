package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;
import java.util.Optional;

public interface RefreshTokensRepository {

    void create(long userId, String tokenHash, OffsetDateTime expiresAt);

    Optional<RefreshToken> findByHash(String tokenHash);

    /** Only an unused token can become used. False means somebody used it before. */
    boolean markUsed(long id);

    void revokeAllForUser(long userId);
}
