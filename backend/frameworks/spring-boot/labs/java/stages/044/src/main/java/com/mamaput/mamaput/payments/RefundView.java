package com.mamaput.mamaput.payments;

public record RefundView(long id, int amountKobo, String reason, String status) {

    static RefundView of(Refund refund) {
        return new RefundView(refund.id(), refund.amountKobo(), refund.reason(), refund.status());
    }
}
