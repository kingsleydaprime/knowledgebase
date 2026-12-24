package com.mamaput.mamaput.payments;

/** What the payment company says about a payment. status is their word, like "success" or "abandoned". */
public record SeenPayment(String status, int amountKobo, String currency) {
}
