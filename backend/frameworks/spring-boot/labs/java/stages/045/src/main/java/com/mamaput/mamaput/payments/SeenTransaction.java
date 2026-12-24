package com.mamaput.mamaput.payments;

import java.time.Instant;

/** One line of the payment company's list. status is their word, like "success". */
public record SeenTransaction(String reference, String status, int amountKobo, String currency, Integer feesKobo,
                              Instant paidAt) {
}
