package com.mamaput.mamaput.kitchen;

/** The columns of the board. And a card that's gone, which nobody sees. */
public enum Place {
    WAITING_FOR_RIDER, TO_COOK, TO_PACK, READY, GONE;

    static Place of(String status, boolean delivery) {
        return switch (status) {
            case "awaiting_rider" -> WAITING_FOR_RIDER;
            case "pending" -> TO_COOK;
            case "ready" -> delivery ? TO_PACK : READY;
            case "collected", "cancelled" -> GONE;
            default -> throw new IllegalArgumentException("no place for " + status);
        };
    }
}
