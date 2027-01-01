package com.mamaput.mamaput.delivery;

/** Everything that can happen to a delivery. */
public sealed interface News {

    record Paid() implements News { }

    /** They have our wish. That's not a rider yet. */
    record Accepted(int attempt, String bookingId) implements News { }

    record RiderFound(int attempt, String bookingId) implements News { }

    record PickedUp(String bookingId) implements News { }

    record Arrived(String bookingId) implements News { }
}
