package com.mamaput.mamaput.payments;

/** The places where money can be. */
public enum Account {
    /** What customers gave us. Below zero, because the money left them. */
    CUSTOMERS("customers"),
    /** What belongs to Mama. */
    MAMA_PUT("mama_put"),
    /** What Paystack kept for its work. */
    PAYSTACK_FEES("paystack_fees");

    private final String wire;

    Account(String wire) {
        this.wire = wire;
    }

    public String wire() {
        return wire;
    }
}
