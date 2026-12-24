package com.mamaput.mamaput.webhooks;

import com.mamaput.mamaput.shared.Backoff;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.util.Optional;
import java.util.concurrent.ThreadLocalRandom;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;

@Component
public class WebhookSender {

    static final int MOST_TRIES = 15;

    private static final Logger LOG = LoggerFactory.getLogger(WebhookSender.class);

    private final WebhookDeliveries deliveries;
    private final RestClient partner;
    private final Clock clock;
    private final String secret;

    public WebhookSender(WebhookDeliveries deliveries, RestClient partnerRestClient, Clock clock,
                         @Value("${mama.put.okada-secret}") String secret) {
        if (secret.isBlank()) {
            throw new IllegalStateException("OKADA_WEBHOOK_SECRET must be set");
        }
        this.deliveries = deliveries;
        this.partner = partnerRestClient;
        this.clock = clock;
        this.secret = secret;
    }

    @Scheduled(fixedDelayString = "${mama.put.webhook-pause}", initialDelayString = "${mama.put.webhook-pause}")
    public void sendAllDue() {
        Optional<Delivery> next = deliveries.claimNext();
        while (next.isPresent()) {
            sendOne(next.get());
            next = deliveries.claimNext();
        }
    }

    private void sendOne(Delivery delivery) {
        String error = send(delivery);
        if (error == null) {
            deliveries.delivered(delivery.id());
        } else if (delivery.attempts() >= MOST_TRIES) {
            LOG.error("webhook {} given up after {} tries: {}", delivery.id(), delivery.attempts(), error);
            deliveries.failed(delivery.id(), error, null);
        } else {
            Duration wait = Backoff.pause(delivery.attempts(), ThreadLocalRandom.current().nextDouble());
            LOG.warn("webhook {} failed ({}), again in {} s", delivery.id(), error, wait.toSeconds());
            deliveries.failed(delivery.id(), error, wait);
        }
    }

    /** Sends it once. Returns what went wrong, or null if they said thanks. */
    private String send(Delivery delivery) {
        long now = clock.instant().getEpochSecond();
        byte[] signed = (now + "." + delivery.body()).getBytes(StandardCharsets.UTF_8);
        try {
            HttpStatusCode status = partner.post()
                    .uri(delivery.url())
                    .contentType(MediaType.APPLICATION_JSON)
                    .header("MamaPut-Signature", "t=" + now + ",v1=" + Signatures.sign("HmacSHA256", secret, signed))
                    .body(delivery.body().getBytes(StandardCharsets.UTF_8))   // the same bytes that we signed
                    .retrieve()
                    .toBodilessEntity()
                    .getStatusCode();
            return status.is2xxSuccessful() ? null : "they answered " + status.value();   // a redirect is no thanks
        } catch (RestClientResponseException ex) {
            return "they answered " + ex.getStatusCode().value();
        } catch (RestClientException ex) {
            return "no answer";
        }
    }
}
