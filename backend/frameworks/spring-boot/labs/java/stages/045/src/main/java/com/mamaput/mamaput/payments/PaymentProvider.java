package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.List;

/** The company that takes the money. Nobody else in the app knows which one it is. */
public interface PaymentProvider {

    /** Returns the address of the page where the customer pays. */
    String startCheckout(String email, int amountKobo, String reference);

    /** Asks what really happened to this payment. */
    SeenPayment verify(String reference);

    /** Gives money back, and returns their number for this refund. Calling it twice gives it back twice. */
    String refund(String reference, int amountKobo);

    /** All refunds they have for this payment. */
    List<SeenRefund> refundsOf(String reference);

    /** Everything they were paid on these days, in their own time zone. Also what went back later. */
    List<SeenTransaction> paidBetween(LocalDate from, LocalDate to);
}
