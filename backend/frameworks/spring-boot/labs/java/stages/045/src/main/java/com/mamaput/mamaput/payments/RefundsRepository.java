package com.mamaput.mamaput.payments;

import java.util.List;
import java.util.Optional;

public interface RefundsRepository {

    /** requestedBy is null when the app decided it by itself. */
    Refund create(long paymentId, int amountKobo, String reason, Long requestedBy);

    Optional<Refund> findById(long id);

    List<Refund> ofPayment(long paymentId);

    /** From requested to sending. True only for the first caller, so only one may call Paystack. */
    boolean startSending(long id);

    /** From sending to pending: Paystack has it, and this is its number for it. */
    void markPending(long id, String providerId);

    /** From pending to processed. True only for the first caller. */
    boolean markProcessed(long id);

    /** True only for the first caller. */
    boolean markFailed(long id);

    /** The payments with a refund on its way. At most 100, the oldest first. */
    List<String> referencesOnTheWay();

    /** Still in sending, and older than an hour. */
    List<Refund> stuck();
}
