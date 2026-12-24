package com.mamaput.mamaput.webhooks;

import java.time.Clock;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

/** Writes down what our partners should hear. WebhookSender sends it. */
@Component
public class PartnerWebhooks {

    record Event(UUID id, String event, String createdAt, OrderReady data) {
    }

    record OrderReady(long orderId, int plates) {
    }

    private final WebhookDeliveries deliveries;
    private final ObjectMapper objectMapper;
    private final Clock clock;
    private final String okadaUrl;

    public PartnerWebhooks(WebhookDeliveries deliveries, ObjectMapper objectMapper, Clock clock,
                           @Value("${mama.put.okada-url}") String okadaUrl) {
        this.deliveries = deliveries;
        this.objectMapper = objectMapper;
        this.clock = clock;
        this.okadaUrl = okadaUrl;
    }

    /** Call this inside the transaction that makes the order ready. */
    public void orderReady(long orderId, int plates) {
        UUID id = UUID.randomUUID();
        Event event = new Event(id, "order.ready", clock.instant().toString(), new OrderReady(orderId, plates));
        deliveries.add(id, okadaUrl, objectMapper.writeValueAsString(event));
    }
}
