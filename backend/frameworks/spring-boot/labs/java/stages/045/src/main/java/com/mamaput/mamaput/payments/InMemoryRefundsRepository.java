package com.mamaput.mamaput.payments;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryRefundsRepository implements RefundsRepository {

    private final Map<Long, Refund> byId = new LinkedHashMap<>();
    private final PaymentsRepository payments;

    public InMemoryRefundsRepository(PaymentsRepository payments) {
        this.payments = payments;
    }

    @Override
    public synchronized Refund create(long paymentId, int amountKobo, String reason, Long requestedBy) {
        Refund refund = new Refund(byId.size() + 1, paymentId, amountKobo, reason, "requested", null);
        byId.put(refund.id(), refund);
        return refund;
    }

    @Override
    public synchronized Optional<Refund> findById(long id) {
        return Optional.ofNullable(byId.get(id));
    }

    @Override
    public synchronized List<Refund> ofPayment(long paymentId) {
        return byId.values().stream().filter(refund -> refund.paymentId() == paymentId).toList();
    }

    @Override
    public boolean startSending(long id) {
        return change(id, Set.of("requested"), "sending", null);
    }

    @Override
    public void markPending(long id, String providerId) {
        change(id, Set.of("sending"), "pending", providerId);
    }

    @Override
    public boolean markProcessed(long id) {
        return change(id, Set.of("pending"), "processed", null);
    }

    @Override
    public boolean markFailed(long id) {
        return change(id, Set.of("sending", "pending"), "failed", null);
    }

    private synchronized boolean change(long id, Set<String> from, String to, String providerId) {
        Refund old = byId.get(id);
        if (!from.contains(old.status())) {
            return false;
        }
        byId.put(id, new Refund(id, old.paymentId(), old.amountKobo(), old.reason(), to,
                providerId == null ? old.providerId() : providerId));
        return true;
    }

    @Override
    public synchronized List<String> referencesOnTheWay() {
        return byId.values().stream().filter(refund -> Set.of("sending", "pending").contains(refund.status()))
                .map(refund -> payments.findById(refund.paymentId()).orElseThrow().reference()).distinct().toList();
    }

    @Override
    public synchronized List<Refund> stuck() {   // it doesn't know how old they are
        return byId.values().stream().filter(refund -> refund.status().equals("sending")).toList();
    }
}
