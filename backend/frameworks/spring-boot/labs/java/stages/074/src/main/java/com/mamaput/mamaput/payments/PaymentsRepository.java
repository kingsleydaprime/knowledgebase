package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;
import java.util.Set;

public interface PaymentsRepository {

    Payment create(long orderId, String reference, int amountKobo);

    Optional<Payment> findById(long id);

    Optional<Payment> findByReference(String reference);

    /** The same, but nobody else can do this until our transaction ends. */
    Optional<Payment> findByReferenceForUpdate(String reference);

    /** Everything that came in for this order. Nobody else can give it back until our transaction ends. */
    List<Payment> succeededForUpdate(long orderId);

    /** Started 15 minutes to a day ago, and not paid yet. At most 100, the oldest first. */
    List<Payment> unfinished();

    /** Everything that was started for this order and isn't paid. */
    List<Payment> unfinishedFor(long orderId);

    /** What we counted on this day in Lagos, and everything with one of these references. */
    List<Payment> toCompare(LocalDate day, Set<String> references);

    /** True only for the first caller. A payment that failed before can still succeed. */
    boolean markSucceeded(String reference);

    void markFailed(String reference);
}
