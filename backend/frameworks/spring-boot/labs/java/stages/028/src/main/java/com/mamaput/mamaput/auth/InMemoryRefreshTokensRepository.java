package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryRefreshTokensRepository implements RefreshTokensRepository {

    private final List<RefreshToken> tokens = new ArrayList<>();
    private long nextId = 1;

    @Override
    public synchronized void create(long userId, String tokenHash, OffsetDateTime expiresAt) {
        tokens.add(new RefreshToken(nextId++, userId, tokenHash, expiresAt, null, null));
    }

    @Override
    public synchronized Optional<RefreshToken> findByHash(String tokenHash) {
        return tokens.stream().filter(token -> token.tokenHash().equals(tokenHash)).findFirst();
    }

    @Override
    public synchronized boolean markUsed(long id) {
        for (int i = 0; i < tokens.size(); i++) {
            RefreshToken token = tokens.get(i);
            if (token.id() == id && token.usedAt() == null) {
                tokens.set(i, new RefreshToken(id, token.userId(), token.tokenHash(), token.expiresAt(),
                        OffsetDateTime.now(), token.revokedAt()));
                return true;
            }
        }
        return false;
    }

    @Override
    public synchronized void revokeAllForUser(long userId) {
        tokens.replaceAll(token -> token.userId() != userId || token.revokedAt() != null ? token
                : new RefreshToken(token.id(), userId, token.tokenHash(), token.expiresAt(),
                        token.usedAt(), OffsetDateTime.now()));
    }
}
