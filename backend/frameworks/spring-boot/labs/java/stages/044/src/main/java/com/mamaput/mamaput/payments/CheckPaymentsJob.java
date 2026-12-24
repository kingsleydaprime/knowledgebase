package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** The safety net under Paystack's webhooks: asks about all payments and refunds that aren't finished. */
@Component
public class CheckPaymentsJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(CheckPaymentsJob.class);

    private final PaymentsRepository payments;
    private final PaymentsService service;
    private final PaymentProvider provider;
    private final RefundsRepository refunds;
    private final RefundsService refundsService;

    public CheckPaymentsJob(PaymentsRepository payments, PaymentsService service, PaymentProvider provider,
                            RefundsRepository refunds, RefundsService refundsService) {
        this.payments = payments;
        this.service = service;
        this.provider = provider;
        this.refunds = refunds;
        this.refundsService = refundsService;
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
        for (String reference : refunds.referencesOnTheWay()) {
            try {
                refundsService.check(reference);
            } catch (PaymentCompanyException ex) {
                if (++noAnswer == 5) {
                    throw ex;
                }
            }
        }
        LOG.info("checked payments: {} were paid and we didn't know", found);
    }
}
