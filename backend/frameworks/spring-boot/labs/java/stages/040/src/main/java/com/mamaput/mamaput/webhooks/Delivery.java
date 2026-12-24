package com.mamaput.mamaput.webhooks;

import java.util.UUID;

/** One webhook to send. attempts counts this try too. */
public record Delivery(UUID id, String url, String body, int attempts) {
}
