package com.mamaput.mamaput.payments;

import java.util.Optional;

public interface PaymentsRepository {

    Payment create(long orderId, String reference, int amountKobo);

    Optional<Payment> findById(long id);

    Optional<Payment> findByReference(String reference);

    /** True only for the first caller. A payment that failed before can still succeed. */
    boolean markSucceeded(String reference);

    void markFailed(String reference);

    void markReceiptSent(long id);
}
