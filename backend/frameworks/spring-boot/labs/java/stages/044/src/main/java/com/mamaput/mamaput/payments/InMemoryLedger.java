package com.mamaput.mamaput.payments;

import java.util.LinkedHashMap;
import java.util.Map;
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
}
