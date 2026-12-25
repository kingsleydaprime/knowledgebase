package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrderCancelledException;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class PaymentsService {

    private static final Logger LOG = LoggerFactory.getLogger(PaymentsService.class);

    private final PaymentsRepository payments;
    private final OrdersService orders;
    private final UsersRepository users;
    private final PaymentProvider provider;
    private final Transactions transactions;
    private final JobsStore jobs;
    private final Ledger ledger;
    private final RefundsService refunds;

    public PaymentsService(PaymentsRepository payments, OrdersService orders,
                           UsersRepository users, PaymentProvider provider, Transactions transactions,
                           JobsStore jobs, Ledger ledger, RefundsService refunds) {
        this.payments = payments;
        this.orders = orders;
        this.users = users;
        this.provider = provider;
        this.transactions = transactions;
        this.jobs = jobs;
        this.ledger = ledger;
        this.refunds = refunds;
    }

    public CheckoutStarted startCheckout(AuthUser actor, long orderId) {
        Order order = orders.get(actor, orderId);   // 404 if it's somebody else's
        if (order.paidAt() != null) {
            throw new OrderAlreadyPaidException();
        }
        if (order.status().equals("cancelled")) {
            throw new OrderCancelledException();
        }
        String email = users.findById(actor.id()).orElseThrow().email();
        String reference = "mp-" + orderId + "-" + UUID.randomUUID();
        int amountKobo = order.totalNaira() * 100;
        payments.create(orderId, reference, amountKobo);   // first our own note, then the call
        return new CheckoutStarted(reference, provider.startCheckout(email, amountKobo, reference));
    }

    /** The only place where a payment is counted. It may be called as often as you like. */
    public Outcome settle(String reference, SeenPayment seen) {
        Payment payment = payments.findByReference(reference).orElse(null);
        if (payment == null) {
            LOG.warn("news about a payment we never started: {}", reference);
            return Outcome.UNKNOWN;
        }
        if ("failed".equals(seen.status())) {
            payments.markFailed(reference);
            return Outcome.FAILED;
        }
        if (!"success".equals(seen.status())) {
            return Outcome.WAITING;   // "abandoned", "ongoing", "pending": the customer isn't done
        }
        if (seen.amountKobo() != payment.amountKobo() || !"NGN".equals(seen.currency())) {
            LOG.error("WRONG AMOUNT for {}: we asked for {} kobo and {} {} came",
                    reference, payment.amountKobo(), seen.amountKobo(), seen.currency());
            return Outcome.NEEDS_A_PERSON;
        }
        if (seen.feesKobo() == null) {
            LOG.warn("Paystack didn't say what it kept of {}, so the books say 0", reference);
        }
        int feesKobo = seen.feesKobo() == null ? 0 : seen.feesKobo();
        return transactions.inTransaction(() -> {
            if (!payments.markSucceeded(reference)) {
                return Outcome.ALREADY_COUNTED;
            }
            ledger.post(Movement.capture(reference, payment.amountKobo(), feesKobo));   // it came, needed or not
            if (!orders.markPaid(payment.orderId(), payment.amountKobo() / 100)) {
                refunds.writeDown(payment, payment.amountKobo(), "not-needed", null);
                LOG.warn("{} goes back: order {} was paid before, is cancelled, or costs something else now",
                        reference, payment.orderId());
                return Outcome.SENT_BACK;
            }
            jobs.add(JobKind.SEND_RECEIPT, String.valueOf(payment.id()), Duration.ZERO);
            return Outcome.PAID;
        });
    }

    /** Where is my payment? If we don't know yet, we ask the payment company. */
    public PaymentView check(AuthUser actor, String reference) {
        Payment payment = payments.findByReference(reference).orElseThrow(PaymentNotFoundException::new);
        try {
            orders.get(actor, payment.orderId());
        } catch (OrderNotFoundException ex) {
            throw new PaymentNotFoundException();   // the same answer as for a payment that doesn't exist
        }
        if (!payment.status().equals("succeeded")) {
            settle(reference, provider.verify(reference));
        }
        Payment now = payments.findByReference(reference).orElseThrow();
        return new PaymentView(now.reference(), now.orderId(), now.status());
    }
}
