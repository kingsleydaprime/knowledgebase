package com.mamaput.mamaput.webhooks;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class WebhookJob implements JobHandler {

    private final WebhookDeliveries deliveries;
    private final RestClient partner;
    private final Clock clock;
    private final String secret;

    public WebhookJob(WebhookDeliveries deliveries, RestClient partnerRestClient, Clock clock,
                      @Value("${mama.put.okada-secret}") String secret) {
        if (secret.isBlank()) {
            throw new IllegalStateException("OKADA_WEBHOOK_SECRET must be set");
        }
        this.deliveries = deliveries;
        this.partner = partnerRestClient;
        this.clock = clock;
        this.secret = secret;
    }

    @Override
    public JobKind kind() {
        return JobKind.SEND_WEBHOOK;
    }

    @Override
    public void run(String deliveryId) {
        Delivery delivery = deliveries.findById(UUID.fromString(deliveryId)).orElseThrow();
        if (delivery.delivered()) {
            return;
        }
        long now = clock.instant().getEpochSecond();
        byte[] signed = (now + "." + delivery.body()).getBytes(StandardCharsets.UTF_8);
        HttpStatusCode status = partner.post()
                .uri(delivery.url())
                .contentType(MediaType.APPLICATION_JSON)
                .header("MamaPut-Signature", "t=" + now + ",v1=" + Signatures.sign("HmacSHA256", secret, signed))
                .body(delivery.body().getBytes(StandardCharsets.UTF_8))   // the same bytes that we signed
                .retrieve()
                .toBodilessEntity()   // throws on 4xx, on 5xx, and when nobody answers
                .getStatusCode();
        if (!status.is2xxSuccessful()) {
            throw new IllegalStateException("they answered " + status.value());   // a redirect is no thanks
        }
        deliveries.markDelivered(delivery.id());
    }
}
