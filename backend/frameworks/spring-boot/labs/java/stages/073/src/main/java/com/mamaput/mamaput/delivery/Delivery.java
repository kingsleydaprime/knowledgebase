package com.mamaput.mamaput.delivery;

/** attempt: how often we have asked for a rider. bookingId is null as long as we don't know it. */
public record Delivery(long orderId, String address, State state, int attempt, String bookingId) {

    /** What we ask Okada Riders with, and what their news comes back with: order 42, second attempt. */
    static String reference(long orderId, int attempt) {
        return orderId + ":" + attempt;
    }
}
