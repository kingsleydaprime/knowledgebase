package com.mamaput.mamaput.payments;

public enum Outcome {
    /** The order is paid now. */
    PAID,
    /** We knew already. */
    ALREADY_COUNTED,
    /** The money came, but this order doesn't need it. It goes back. */
    SENT_BACK,
    /** Not the amount we asked for. Somebody must look. */
    NEEDS_A_PERSON,
    /** The card was refused. The customer may still try another one. */
    FAILED,
    /** Nothing has happened yet. */
    WAITING,
    /** We never started this payment. */
    UNKNOWN
}
