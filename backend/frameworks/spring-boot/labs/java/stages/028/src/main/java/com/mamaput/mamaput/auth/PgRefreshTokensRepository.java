package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgRefreshTokensRepository implements RefreshTokensRepository {

    private final NamedParameterJdbcTemplate jdbc;

    public PgRefreshTokensRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public void create(long userId, String tokenHash, OffsetDateTime expiresAt) {
        jdbc.update("INSERT INTO refresh_tokens (user_id, token_hash, expires_at) "
                        + "VALUES (:userId, :tokenHash, :expiresAt)",
                Map.of("userId", userId, "tokenHash", tokenHash, "expiresAt", expiresAt));
    }

    @Override
    public Optional<RefreshToken> findByHash(String tokenHash) {
        return jdbc.query(
                "SELECT id, user_id, token_hash, expires_at, used_at, revoked_at "
                        + "FROM refresh_tokens WHERE token_hash = :tokenHash",
                Map.of("tokenHash", tokenHash),
                (rs, rowNum) -> new RefreshToken(
                        rs.getLong("id"),
                        rs.getLong("user_id"),
                        rs.getString("token_hash"),
                        rs.getObject("expires_at", OffsetDateTime.class),
                        rs.getObject("used_at", OffsetDateTime.class),
                        rs.getObject("revoked_at", OffsetDateTime.class))).stream().findFirst();
    }

    @Override
    public boolean markUsed(long id) {
        int changed = jdbc.update(
                "UPDATE refresh_tokens SET used_at = now() WHERE id = :id AND used_at IS NULL",
                Map.of("id", id));
        return changed == 1;
    }

    @Override
    public void revokeAllForUser(long userId) {
        jdbc.update("UPDATE refresh_tokens SET revoked_at = now() "
                + "WHERE user_id = :userId AND revoked_at IS NULL", Map.of("userId", userId));
    }
}
