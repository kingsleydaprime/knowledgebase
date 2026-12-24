package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** The safety net under Paystack's webhooks: asks about every payment that we've heard nothing of. */
@Component
public class CheckPaymentsJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(CheckPaymentsJob.class);

    private final PaymentsRepository payments;
    private final PaymentsService service;
    private final PaymentProvider provider;

    public CheckPaymentsJob(PaymentsRepository payments, PaymentsService service, PaymentProvider provider) {
        this.payments = payments;
        this.service = service;
        this.provider = provider;
    }

    @Override
    public JobKind kind() {
        return JobKind.CHECK_PAYMENTS;
    }

    @Override
    public void run(String hour) {
        int found = 0;
        int noAnswer = 0;
        for (Payment payment : payments.unfinished()) {
            try {
                if (service.settle(payment.reference(), provider.verify(payment.reference())) == Outcome.PAID) {
                    found++;
                }
            } catch (PaymentCompanyException ex) {
                if (++noAnswer == 5) {
                    throw ex;   // Paystack is down, so asking about the others is no use. Try all this again later.
                }
            }
        }
        LOG.info("checked payments: {} were paid and we didn't know", found);
    }
}
