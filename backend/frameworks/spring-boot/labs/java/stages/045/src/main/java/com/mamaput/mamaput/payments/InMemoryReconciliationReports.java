package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryReconciliationReports implements ReconciliationReports {

    private final Map<LocalDate, ReconciliationReport> byDay = new ConcurrentHashMap<>();

    @Override
    public void save(ReconciliationReport report) {
        byDay.put(report.day(), report);
    }

    @Override
    public Optional<ReconciliationReport> of(LocalDate day) {
        return Optional.ofNullable(byDay.get(day));
    }
}
