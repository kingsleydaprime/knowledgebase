package com.mamaput.mamaput.orders;

import java.time.LocalDate;
import java.util.HashMap;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryDailySummaries implements DailySummaries {

    private final Map<LocalDate, DailySummary> days = new HashMap<>();

    @Override
    public synchronized DailySummary keep(LocalDate day, DayTotal total) {
        return days.computeIfAbsent(day, same -> new DailySummary(day, total.paidOrders(), total.totalNaira(), false));
    }

    @Override
    public synchronized void markSent(LocalDate day) {
        days.computeIfPresent(day, (same, old) -> new DailySummary(day, old.paidOrders(), old.totalNaira(), true));
    }
}
