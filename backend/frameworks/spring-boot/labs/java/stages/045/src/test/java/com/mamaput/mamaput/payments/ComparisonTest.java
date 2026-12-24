package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.time.LocalDate;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** 9 December in Lagos runs from 23:00 on the 8th to 23:00 on the 9th in UTC. */
class ComparisonTest {

    private final Map<String, SeenTransaction> theirs = new LinkedHashMap<>();
    private final Map<String, Payment> ours = new LinkedHashMap<>();
    private final Map<String, Long> fees = new LinkedHashMap<>();

    private void theirs(String reference, int amountKobo, String paidAt) {
        theirs.put(reference, new SeenTransaction(reference, "success", amountKobo, "NGN", 100, Instant.parse(paidAt)));
    }

    private void ours(String reference, int amountKobo, String status) {
        ours.put(reference, new Payment(1, 1, reference, amountKobo, status, false));
        if (status.equals("succeeded")) {
            fees.put(reference, 100L);
        }
    }

    private Comparison compare() {
        return Comparison.of(LocalDate.of(2026, 12, 9), theirs, ours, fees);
    }

    @Test
    void everyDifferenceHasItsKind() {
        theirs("mp-41", 300_000, "2026-12-09T11:00:00Z");
        ours("mp-41", 300_000, "succeeded");
        theirs("mp-42", 150_000, "2026-12-09T11:00:00Z");
        ours("mp-42", 150_000, "succeeded");
        theirs("mp-43", 450_000, "2026-12-09T11:00:00Z");
        ours("mp-43", 450_000, "started");
        theirs("mp-44", 200_000, "2026-12-09T11:00:00Z");
        ours("mp-44", 250_000, "started");
        ours("mp-45", 120_000, "succeeded");
        theirs("mp-46", 100_000, "2026-12-09T11:00:00Z");
        theirs("mp-47", 100_000, "2026-12-09T11:00:00Z");
        ours("mp-47", 100_000, "succeeded");
        fees.put("mp-47", 0L);
        theirs("mp-48", 100_000, "2026-12-09T11:00:00Z");
        ours("mp-48", 100_000, "succeeded");
        fees.remove("mp-48");
        theirs("a-link-mama-sent", 100_000, "2026-12-09T11:00:00Z");

        Comparison result = compare();
        assertEquals(2, result.matched());
        assertEquals(List.of("mp-43"), result.toSettle().stream().map(SeenTransaction::reference).toList());
        assertEquals(List.of("mp-45"), result.onlyHere().stream().map(Payment::reference).toList());
        assertEquals(List.of("wrong-amount mp-44", "unknown-here mp-46", "wrong-fee mp-47", "not-in-the-books mp-48"),
                result.problems().stream().map(problem -> problem.kind() + " " + problem.reference()).toList());
    }

    @Test
    void theDayIsADayInLagos() {
        theirs("mp-1", 100, "2026-12-08T22:59:59Z");   // one second before midnight, so still the 8th
        theirs("mp-2", 100, "2026-12-08T23:00:00Z");
        theirs("mp-3", 100, "2026-12-09T22:59:59Z");
        theirs("mp-4", 100, "2026-12-09T23:00:00Z");   // the 10th already
        theirs.keySet().forEach(reference -> ours(reference, 100, "succeeded"));
        assertEquals(2, compare().matched());
        assertEquals(List.of(), compare().onlyHere());   // the neighbours are on the list, so nobody misses them
        theirs.keySet().forEach(reference -> ours(reference, 100, "started"));
        assertEquals(List.of("mp-2", "mp-3"), compare().toSettle().stream().map(SeenTransaction::reference).toList());
    }
}
