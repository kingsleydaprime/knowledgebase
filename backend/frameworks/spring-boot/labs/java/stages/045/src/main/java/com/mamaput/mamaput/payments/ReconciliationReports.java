package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.Optional;

public interface ReconciliationReports {

    /** Keeps this report. An older one for the same day is replaced. */
    void save(ReconciliationReport report);

    Optional<ReconciliationReport> of(LocalDate day);
}
