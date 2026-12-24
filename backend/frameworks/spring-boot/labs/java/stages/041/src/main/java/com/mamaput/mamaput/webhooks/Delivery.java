package com.mamaput.mamaput.webhooks;

import java.util.UUID;

/** One webhook that a partner should get. */
public record Delivery(UUID id, String url, String body, boolean delivered) {
}
