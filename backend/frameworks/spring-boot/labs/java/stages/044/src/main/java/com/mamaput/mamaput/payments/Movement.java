package com.mamaput.mamaput.payments;

import java.util.Map;

/** One event that moves money. A movement that doesn't add up to zero can't be made. */
public record Movement(String reference, Map<Account, Long> entries) {

    public Movement {
        long sum = entries.values().stream().mapToLong(Long::longValue).sum();
        if (sum != 0) {
            throw new IllegalArgumentException(reference + " adds up to " + sum + ", not to 0");
        }
    }

    static Movement capture(String paymentReference, long amountKobo, long feesKobo) {
        return new Movement("capture:" + paymentReference, Map.of(
                Account.CUSTOMERS, -amountKobo,
                Account.MAMA_PUT, amountKobo - feesKobo,
                Account.PAYSTACK_FEES, feesKobo));
    }

    static Movement refund(long refundId, long amountKobo) {
        return new Movement("refund:" + refundId, Map.of(
                Account.MAMA_PUT, -amountKobo,
                Account.CUSTOMERS, amountKobo));
    }
}
