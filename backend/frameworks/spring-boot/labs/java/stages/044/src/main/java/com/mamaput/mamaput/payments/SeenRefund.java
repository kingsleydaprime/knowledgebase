package com.mamaput.mamaput.payments;

/** What the payment company says about a refund. status is their word, like "pending" or "processed". */
public record SeenRefund(String providerId, int amountKobo, String status) {
}
