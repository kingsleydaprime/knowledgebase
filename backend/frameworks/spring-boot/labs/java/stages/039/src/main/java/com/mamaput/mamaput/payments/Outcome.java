package com.mamaput.mamaput.payments;

public enum Outcome {
    /** The order is paid now. */
    PAID,
    /** We knew already. */
    ALREADY_COUNTED,
    /** The money came, but it doesn't pay for this order. Somebody must look, and maybe give it back. */
    NEEDS_A_PERSON,
    /** The card was refused. The customer may still try another one. */
    FAILED,
    /** Nothing has happened yet. */
    WAITING,
    /** We never started this payment. */
    UNKNOWN
}
