package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class PaymentCompanyException extends ApiException {

    public PaymentCompanyException() {
        super(ErrorKind.BAD_GATEWAY, "payment-company-problem",
                "We couldn't reach the payment company. Please try again in a moment.");
    }
}
