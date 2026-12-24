package com.mamaput.mamaput.payments;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryLedger implements Ledger {

    private final Map<String, Movement> movements = new LinkedHashMap<>();

    @Override
    public synchronized boolean post(Movement movement) {
        return movements.putIfAbsent(movement.reference(), movement) == null;
    }

    @Override
    public synchronized Map<String, Long> fees(Set<String> paymentReferences) {
        return paymentReferences.stream().filter(reference -> movements.containsKey("capture:" + reference))
                .collect(Collectors.toMap(reference -> reference,
                        reference -> movements.get("capture:" + reference).entries().get(Account.PAYSTACK_FEES)));
    }

    @Override
    public List<String> unbalanced() {
        return List.of();   // a Movement that doesn't balance can't be made
    }
}
