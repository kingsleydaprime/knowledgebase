package com.mamaput.mamaput.orders;

import java.time.LocalDate;

public interface DailySummaries {

    /** Keeps the numbers of this day. If they're kept already, the old ones stay and come back. */
    DailySummary keep(LocalDate day, DayTotal total);

    void markSent(LocalDate day);
}
