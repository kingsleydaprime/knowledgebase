package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.List;

public record ReconciliationReport(LocalDate day, int matched, int settled, List<Problem> problems) {
}
