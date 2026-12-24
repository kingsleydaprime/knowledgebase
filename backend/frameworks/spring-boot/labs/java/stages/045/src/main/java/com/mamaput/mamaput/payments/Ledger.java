package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** Mama's books. Lines are added and never changed. */
public interface Ledger {

    /** Call this inside a transaction. False if this movement is in the books already. */
    boolean post(Movement movement);

    /** What Paystack kept of these payments, corrections included. No entry if a payment isn't in the books. */
    Map<String, Long> fees(Set<String> paymentReferences);

    /** Movements that don't add up to zero. There should never be one. */
    List<String> unbalanced();
}
