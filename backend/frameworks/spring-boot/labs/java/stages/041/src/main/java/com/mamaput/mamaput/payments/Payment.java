package com.mamaput.mamaput.payments;

/** One try to pay for one order. An order can have several. */
public record Payment(long id, long orderId, String reference, int amountKobo, String status,
                      boolean receiptSent) {
}
