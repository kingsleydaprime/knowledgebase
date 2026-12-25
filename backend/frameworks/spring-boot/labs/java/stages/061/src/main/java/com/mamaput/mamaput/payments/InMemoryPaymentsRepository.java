package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryPaymentsRepository implements PaymentsRepository {

    private final Map<String, Payment> byReference = new LinkedHashMap<>();
    private long nextId = 1;

    @Override
    public synchronized Payment create(long orderId, String reference, int amountKobo) {
        Payment payment = new Payment(nextId++, orderId, reference, amountKobo, "started", false);
        byReference.put(reference, payment);
        return payment;
    }

    @Override
    public synchronized Optional<Payment> findById(long id) {
        return byReference.values().stream().filter(payment -> payment.id() == id).findFirst();
    }

    @Override
    public synchronized List<Payment> unfinished() {   // this list doesn't know how old a payment is
        return byReference.values().stream().filter(payment -> !payment.status().equals("succeeded")).toList();
    }

    @Override
    public synchronized List<Payment> unfinishedFor(long orderId) {
        return unfinished().stream().filter(payment -> payment.orderId() == orderId).toList();
    }

    @Override
    public synchronized List<Payment> toCompare(LocalDate day, Set<String> references) {   // it knows no days either
        return byReference.values().stream().filter(payment -> references.contains(payment.reference())).toList();
    }

    @Override
    public synchronized void markReceiptSent(long id) {
        findById(id).ifPresent(old -> byReference.put(old.reference(), new Payment(id, old.orderId(),
                old.reference(), old.amountKobo(), old.status(), true)));
    }

    @Override
    public synchronized Optional<Payment> findByReference(String reference) {
        return Optional.ofNullable(byReference.get(reference));
    }

    @Override
    public Optional<Payment> findByReferenceForUpdate(String reference) {
        return findByReference(reference);   // no transactions here, so no locks either
    }

    @Override
    public synchronized boolean markSucceeded(String reference) {
        return change(reference, "succeeded", !byReference.get(reference).status().equals("succeeded"));
    }

    @Override
    public synchronized void markFailed(String reference) {
        change(reference, "failed", byReference.get(reference).status().equals("started"));
    }

    private boolean change(String reference, String status, boolean allowed) {
        if (allowed) {
            Payment old = byReference.get(reference);
            byReference.put(reference, new Payment(old.id(), old.orderId(), reference, old.amountKobo(), status,
                    old.receiptSent()));
        }
        return allowed;
    }
}
