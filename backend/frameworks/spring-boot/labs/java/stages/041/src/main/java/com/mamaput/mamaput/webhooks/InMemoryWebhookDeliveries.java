package com.mamaput.mamaput.webhooks;

import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryWebhookDeliveries implements WebhookDeliveries {

    private final Map<UUID, Delivery> deliveries = new ConcurrentHashMap<>();

    @Override
    public void add(UUID id, String url, String body) {
        deliveries.put(id, new Delivery(id, url, body, false));
    }

    @Override
    public Optional<Delivery> findById(UUID id) {
        return Optional.ofNullable(deliveries.get(id));
    }

    @Override
    public void markDelivered(UUID id) {
        deliveries.computeIfPresent(id, (same, old) -> new Delivery(id, old.url(), old.body(), true));
    }
}
