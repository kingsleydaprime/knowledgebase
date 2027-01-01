package com.mamaput.mamaput.delivery;

/** Something that has to be done now. */
public sealed interface Step {

    /** Inside of our own house. */
    record SetOrder(String status) implements Step { }

    /** The plates back into the pot, the money back to the customer, and tell them. */
    record GiveBack(String reason) implements Step { }

    /** Somebody else has to do this, so it becomes a job. */
    record BookRider(int attempt) implements Step { }

    record CancelBooking(String bookingId) implements Step { }
}
