package com.mamaput.mamaput.webhooks;

import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import java.time.Clock;
import java.time.Duration;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

/** Writes down what our partners should hear. WebhookJob sends it. */
@Component
public class PartnerWebhooks {

    record Event(UUID id, String event, String createdAt, OrderReady data) {
    }

    record OrderReady(long orderId, int plates) {
    }

    private final WebhookDeliveries deliveries;
    private final JobsStore jobs;
    private final ObjectMapper objectMapper;
    private final Clock clock;
    private final String okadaUrl;

    public PartnerWebhooks(WebhookDeliveries deliveries, JobsStore jobs, ObjectMapper objectMapper, Clock clock,
                           @Value("${mama.put.okada-url}") String okadaUrl) {
        this.deliveries = deliveries;
        this.jobs = jobs;
        this.objectMapper = objectMapper;
        this.clock = clock;
        this.okadaUrl = okadaUrl;
    }

    /** Call this inside the transaction that makes the order ready. */
    public void orderReady(long orderId, int plates) {
        UUID id = UUID.randomUUID();
        Event event = new Event(id, "order.ready", clock.instant().toString(), new OrderReady(orderId, plates));
        deliveries.add(id, okadaUrl, objectMapper.writeValueAsString(event));
        jobs.add(JobKind.SEND_WEBHOOK, id.toString(), Duration.ZERO);
    }
}
