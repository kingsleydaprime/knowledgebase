package com.mamaput.mamaput.orders;

import java.time.LocalDate;

public record DailySummary(LocalDate day, int paidOrders, long totalNaira, boolean sent) {
}
