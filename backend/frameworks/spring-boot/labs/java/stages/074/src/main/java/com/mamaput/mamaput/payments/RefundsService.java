package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.List;
import java.util.Optional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class RefundsService {

    private static final Logger LOG = LoggerFactory.getLogger(RefundsService.class);

    private final PaymentsRepository payments;
    private final RefundsRepository refunds;
    private final Ledger ledger;
    private final PaymentProvider provider;
    private final Transactions transactions;
    private final JobsStore jobs;

    public RefundsService(PaymentsRepository payments, RefundsRepository refunds, Ledger ledger,
                          PaymentProvider provider, Transactions transactions, JobsStore jobs) {
        this.payments = payments;
        this.refunds = refunds;
        this.ledger = ledger;
        this.provider = provider;
        this.transactions = transactions;
        this.jobs = jobs;
    }

    /** Somebody from the staff gives money back. */
    public RefundView request(AuthUser actor, String reference, int amountKobo) {
        return transactions.inTransaction(() -> {
            Payment payment = payments.findByReferenceForUpdate(reference).orElseThrow(PaymentNotFoundException::new);
            if (!payment.status().equals("succeeded")) {
                throw new PaymentNotSucceededException();
            }
            int given = refunds.ofPayment(payment.id()).stream()
                    .filter(refund -> !refund.status().equals("failed")).mapToInt(Refund::amountKobo).sum();
            if (amountKobo > payment.amountKobo() - given) {
                throw new RefundTooLargeException(payment.amountKobo() - given);
            }
            return RefundView.of(writeDown(payment, amountKobo, "staff", actor.id()));
        });
    }

    /** We couldn't do what was paid for. Whatever the staff has given back already isn't given back twice. */
    public void giveAllBack(long orderId, String reason) {
        for (Payment payment : payments.succeededForUpdate(orderId)) {
            int given = refunds.ofPayment(payment.id()).stream()
                    .filter(refund -> !refund.status().equals("failed")).mapToInt(Refund::amountKobo).sum();
            if (given < payment.amountKobo()) {
                writeDown(payment, payment.amountKobo() - given, reason, null);
            }
        }
    }

    /** The refund and its job. Call this inside a transaction, so that there's never one without the other. */
    Refund writeDown(Payment payment, int amountKobo, String reason, Long requestedBy) {
        Refund refund = refunds.create(payment.id(), amountKobo, reason, requestedBy);
        jobs.add(JobKind.SEND_REFUND, String.valueOf(refund.id()), Duration.ZERO);
        return refund;
    }

    public List<RefundView> of(String reference) {
        Payment payment = payments.findByReference(reference).orElseThrow(PaymentNotFoundException::new);
        return refunds.ofPayment(payment.id()).stream().map(RefundView::of).toList();
    }

    /** Asks Paystack what became of the refunds of this payment. It may be called as often as you like. */
    public void check(String reference) {
        if (payments.findByReference(reference).isEmpty()) {
            LOG.warn("news about a refund of a payment we never started: {}", reference);
            return;
        }
        List<SeenRefund> theirs = provider.refundsOf(reference);   // first the slow call, then the lock
        transactions.inTransaction(() -> {
            Payment payment = payments.findByReferenceForUpdate(reference).orElseThrow();
            for (SeenRefund seen : theirs) {
                ours(payment, seen).ifPresentOrElse(refund -> update(refund, seen), () -> LOG.warn(
                        "Paystack has a refund {} for {} that we didn't ask for", seen.providerId(), reference));
            }
            return null;
        });
    }

    /** The refund with their number. Or else one we sent without hearing the number, if the amount is the same. */
    private Optional<Refund> ours(Payment payment, SeenRefund seen) {
        List<Refund> ours = refunds.ofPayment(payment.id());
        return ours.stream().filter(refund -> seen.providerId().equals(refund.providerId())).findFirst()
                .or(() -> ours.stream().filter(refund -> refund.status().equals("sending")
                        && refund.amountKobo() == seen.amountKobo()).findFirst());
    }

    private void update(Refund refund, SeenRefund seen) {
        refunds.markPending(refund.id(), seen.providerId());   // changes nothing if we knew the number
        switch (seen.status()) {
            case "processed" -> {
                if (refunds.markProcessed(refund.id())) {
                    ledger.post(Movement.refund(refund.id(), refund.amountKobo()));
                }
            }
            case "failed" -> {
                if (refunds.markFailed(refund.id())) {
                    LOG.error("the bank didn't take refund {}: the money is back with us", refund.id());
                }
            }
            case "needs-attention" -> LOG.error("refund {} needs the customer's bank details, see Paystack", refund.id());
            default -> { }   // "pending" or "processing": we ask again later
        }
    }
}
