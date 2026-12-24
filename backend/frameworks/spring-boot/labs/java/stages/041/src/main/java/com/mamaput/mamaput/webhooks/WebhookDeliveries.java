package com.mamaput.mamaput.webhooks;

import java.util.Optional;
import java.util.UUID;

public interface WebhookDeliveries {

    void add(UUID id, String url, String body);

    Optional<Delivery> findById(UUID id);

    void markDelivered(UUID id);
}
