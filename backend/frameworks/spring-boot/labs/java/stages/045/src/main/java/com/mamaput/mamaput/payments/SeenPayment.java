package com.mamaput.mamaput.payments;

/** What the payment company says about a payment. status is their word, like "success". feesKobo is null before that. */
public record SeenPayment(String status, int amountKobo, String currency, Integer feesKobo) {

    /** "reversed" means that it came and went back later. */
    boolean moneyCame() {
        return "success".equals(status) || (status != null && status.startsWith("revers"));
    }
}
