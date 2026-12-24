package com.mamaput.mamaput.payments;

/** The company that takes the money. Nobody else in the app knows which one it is. */
public interface PaymentProvider {

    /** Returns the address of the page where the customer pays. */
    String startCheckout(String email, int amountKobo, String reference);

    /** Asks what really happened to this payment. */
    SeenPayment verify(String reference);
}
