package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersRepository;
import com.mamaput.mamaput.shared.Mailer;
import org.springframework.stereotype.Component;

@Component
public class ReceiptJob implements JobHandler {

    private final PaymentsRepository payments;
    private final OrdersRepository orders;
    private final UsersRepository users;
    private final Mailer mailer;

    public ReceiptJob(PaymentsRepository payments, OrdersRepository orders, UsersRepository users, Mailer mailer) {
        this.payments = payments;
        this.orders = orders;
        this.users = users;
        this.mailer = mailer;
    }

    @Override
    public JobKind kind() {
        return JobKind.SEND_RECEIPT;
    }

    @Override
    public void run(String paymentId) {
        Payment payment = payments.findById(Long.parseLong(paymentId)).orElseThrow();
        Order order = orders.findById(payment.orderId()).orElseThrow();
        if (payment.receiptSent() || order.customerId() == null) {
            return;
        }
        User customer = users.findById(order.customerId()).orElseThrow();
        mailer.send(customer.email(), "Your receipt for order " + order.id(),
                "Thank you, " + customer.name() + "! We got ₦" + "%,d".formatted(payment.amountKobo() / 100) + ".");
        payments.markReceiptSent(payment.id());   // only after sending: two receipts are better than none
    }
}
