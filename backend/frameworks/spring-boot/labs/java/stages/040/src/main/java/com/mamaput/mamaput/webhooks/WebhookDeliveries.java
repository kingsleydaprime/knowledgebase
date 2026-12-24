package com.mamaput.mamaput.webhooks;

import java.time.Duration;
import java.util.Optional;
import java.util.UUID;

public interface WebhookDeliveries {

    /** How long a sender keeps a delivery to itself. After that, somebody else may take it. */
    Duration LEASE = Duration.ofMinutes(1);

    void add(UUID id, String url, String body);

    /** Takes the delivery that has waited longest, and counts the try. Empty if nothing is due. */
    Optional<Delivery> claimNext();

    void delivered(UUID id);

    /** Tries again after wait, or never again if wait is null. */
    void failed(UUID id, String error, Duration wait);
}
