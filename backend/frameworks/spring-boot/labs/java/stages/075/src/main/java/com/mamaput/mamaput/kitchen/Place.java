package com.mamaput.mamaput.kitchen;

/** The three columns of the board. And a card that's gone, which nobody sees. */
public enum Place {
    WAITING_FOR_RIDER, TO_COOK, READY, GONE;

    static Place of(String status) {
        return switch (status) {
            case "awaiting_rider" -> WAITING_FOR_RIDER;
            case "pending" -> TO_COOK;
            case "ready" -> READY;
            case "collected", "cancelled" -> GONE;
            default -> throw new IllegalArgumentException("no place for " + status);
        };
    }
}
