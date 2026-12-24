package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** Sends a refund to Paystack: once, or not at all. Never twice. */
@Component
public class RefundJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(RefundJob.class);

    private final RefundsRepository refunds;
    private final PaymentsRepository payments;
    private final PaymentProvider provider;

    public RefundJob(RefundsRepository refunds, PaymentsRepository payments, PaymentProvider provider) {
        this.refunds = refunds;
        this.payments = payments;
        this.provider = provider;
    }

    @Override
    public JobKind kind() {
        return JobKind.SEND_REFUND;
    }

    @Override
    public void run(String refundId) {
        Refund refund = refunds.findById(Long.parseLong(refundId)).orElseThrow();
        String reference = payments.findById(refund.paymentId()).orElseThrow().reference();
        if (!refunds.startSending(refund.id())) {
            return;   // an earlier try came this far, and nobody knows how much further
        }
        try {
            refunds.markPending(refund.id(), provider.refund(reference, refund.amountKobo()));
        } catch (RefundRefusedException ex) {
            refunds.markFailed(refund.id());
            LOG.error("Paystack refused refund {} of {}: {}", refund.id(), reference, ex.getMessage());
        } catch (PaymentCompanyException ex) {
            LOG.error("NO ANSWER about refund {} of {}: it stays in sending until we know more", refund.id(), reference);
        }
    }
}
