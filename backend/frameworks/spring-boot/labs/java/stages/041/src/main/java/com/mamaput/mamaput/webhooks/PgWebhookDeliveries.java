package com.mamaput.mamaput.webhooks;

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
    public Optional<Delivery> findById(UUID id) {
        return jdbc.query("SELECT url, body, delivered_at IS NOT NULL AS delivered FROM webhook_deliveries WHERE id = :id",
                Map.of("id", id),
                (rs, rowNum) -> new Delivery(id, rs.getString("url"), rs.getString("body"), rs.getBoolean("delivered")))
                .stream().findFirst();
    }

    @Override
    public void markDelivered(UUID id) {
        jdbc.update("UPDATE webhook_deliveries SET delivered_at = now() WHERE id = :id", Map.of("id", id));
    }
}
