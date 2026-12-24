package com.mamaput.mamaput.shared;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgIdempotencyStore implements IdempotencyStore {

    private final NamedParameterJdbcTemplate jdbc;

    public PgIdempotencyStore(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public Claim claim(long userId, String key, String fingerprint) {
        Map<String, Object> params = Map.of("userId", userId, "key", key, "fingerprint", fingerprint,
                "seconds", GIVE_UP_AFTER_SECONDS);
        while (true) {
            int mine = jdbc.update("""
                    INSERT INTO idempotency_keys AS old (user_id, key, fingerprint)
                    VALUES (:userId, :key, :fingerprint)
                    ON CONFLICT (user_id, key) DO UPDATE SET claimed_at = now()
                    WHERE old.status IS NULL
                      AND old.fingerprint = :fingerprint
                      AND old.claimed_at < now() - make_interval(secs => :seconds)
                    """, params);
            if (mine == 1) {
                return new Yours();
            }
            List<Claim> found = jdbc.query("""
                    SELECT fingerprint, status, body, location
                    FROM idempotency_keys WHERE user_id = :userId AND key = :key
                    """, params, (rs, rowNum) -> {
                        if (!rs.getString("fingerprint").equals(fingerprint)) {
                            return new OtherRequest();
                        }
                        Integer status = rs.getObject("status", Integer.class);
                        return status == null ? new StillWorking()
                                : new Finished(status, rs.getString("body"), rs.getString("location"));
                    });
            if (!found.isEmpty()) {
                return found.getFirst();
            }
            // Between our two questions, the other request released the key. So we try to get it again.
        }
    }

    @Override
    public void finish(long userId, String key, Finished answer) {
        Map<String, Object> params = new HashMap<>();   // Map.of doesn't take null, and location can be null
        params.put("userId", userId);
        params.put("key", key);
        params.put("status", answer.status());
        params.put("body", answer.body());
        params.put("location", answer.location());
        jdbc.update("""
                UPDATE idempotency_keys SET status = :status, body = :body, location = :location
                WHERE user_id = :userId AND key = :key
                """, params);
    }

    @Override
    public void release(long userId, String key) {
        jdbc.update("DELETE FROM idempotency_keys WHERE user_id = :userId AND key = :key",
                Map.of("userId", userId, "key", key));
    }
}
