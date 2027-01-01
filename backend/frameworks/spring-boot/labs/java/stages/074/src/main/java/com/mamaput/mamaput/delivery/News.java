package com.mamaput.mamaput.delivery;

/** Everything that can happen to a delivery. */
public sealed interface News {

    record Paid() implements News { }

    /** They have our wish. That's not a rider yet. */
    record Accepted(int attempt, String bookingId) implements News { }

    record RiderFound(int attempt, String bookingId) implements News { }

    record PickedUp(String bookingId) implements News { }

    record Arrived(String bookingId) implements News { }

    /** They say that nobody is free. */
    record NoRider(int attempt) implements News { }

    /** They say nothing, and we've waited long enough for this attempt. */
    record NoAnswer(int attempt) implements News { }

    /** The customer has changed their mind. */
    record NotWanted() implements News { }
}
