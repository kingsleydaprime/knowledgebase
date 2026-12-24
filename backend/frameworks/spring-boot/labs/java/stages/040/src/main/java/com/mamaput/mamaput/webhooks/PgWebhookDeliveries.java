package com.mamaput.mamaput.webhooks;

import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgWebhookDeliveries implements WebhookDeliveries {

    private final NamedParameterJdbcTemplate jdbc;

    public PgWebhookDeliveries(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public void add(UUID id, String url, String body) {
        jdbc.update("INSERT INTO webhook_deliveries (id, url, body) VALUES (:id, :url, :body)",
                Map.of("id", id, "url", url, "body", body));
    }

    @Override
    public Optional<Delivery> claimNext() {
        return jdbc.query("""
                UPDATE webhook_deliveries
                SET attempts = attempts + 1, next_attempt_at = now() + make_interval(secs => :lease)
                WHERE id = (
                    SELECT id FROM webhook_deliveries
                    WHERE next_attempt_at <= now()
                    ORDER BY next_attempt_at
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED)
                RETURNING id, url, body, attempts""",
                Map.of("lease", LEASE.toSeconds()),
                (rs, rowNum) -> new Delivery(rs.getObject("id", UUID.class), rs.getString("url"),
                        rs.getString("body"), rs.getInt("attempts"))).stream().findFirst();
    }

    @Override
    public void delivered(UUID id) {
        jdbc.update("UPDATE webhook_deliveries SET delivered_at = now(), next_attempt_at = NULL WHERE id = :id",
                Map.of("id", id));
    }

    @Override
    public void failed(UUID id, String error, Duration wait) {
        Map<String, Object> params = new HashMap<>();   // Map.of refuses null
        params.put("id", id);
        params.put("error", error);
        params.put("seconds", wait == null ? null : wait.toSeconds());
        jdbc.update("""
                UPDATE webhook_deliveries
                SET last_error = :error, next_attempt_at = now() + make_interval(secs => CAST(:seconds AS integer))
                WHERE id = :id AND delivered_at IS NULL""", params);   // null seconds make it NULL: never again
    }
}
