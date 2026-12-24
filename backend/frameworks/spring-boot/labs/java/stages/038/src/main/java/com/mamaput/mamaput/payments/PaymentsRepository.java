package com.mamaput.mamaput.payments;

public interface PaymentsRepository {

    Payment create(long orderId, String reference, int amountKobo);
}
