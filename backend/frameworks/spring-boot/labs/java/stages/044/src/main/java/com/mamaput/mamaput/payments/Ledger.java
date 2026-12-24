package com.mamaput.mamaput.payments;

/** Mama's books. Lines are added and never changed. */
public interface Ledger {

    /** Call this inside a transaction. False if this movement is in the books already. */
    boolean post(Movement movement);
}
