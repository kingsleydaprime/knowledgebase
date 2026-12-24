package com.mamaput.mamaput.payments;

import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryPaymentsRepository implements PaymentsRepository {

    private final Map<String, Payment> byReference = new LinkedHashMap<>();
    private long nextId = 1;

    @Override
    public synchronized Payment create(long orderId, String reference, int amountKobo) {
        Payment payment = new Payment(nextId++, orderId, reference, amountKobo, "started");
        byReference.put(reference, payment);
        return payment;
    }
}
