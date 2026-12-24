package com.mamaput.mamaput.payments;

/** status is requested, sending, pending, processed or failed. providerId is Paystack's number for it, once we know it. */
public record Refund(long id, long paymentId, int amountKobo, String reason, String status, String providerId) {
}
