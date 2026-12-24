package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrdersService;
import java.util.UUID;
import org.springframework.stereotype.Service;

@Service
public class PaymentsService {

    private final PaymentsRepository payments;
    private final OrdersService orders;
    private final UsersRepository users;
    private final PaymentProvider provider;

    public PaymentsService(PaymentsRepository payments, OrdersService orders,
                           UsersRepository users, PaymentProvider provider) {
        this.payments = payments;
        this.orders = orders;
        this.users = users;
        this.provider = provider;
    }

    public CheckoutStarted startCheckout(AuthUser actor, long orderId) {
        Order order = orders.get(actor, orderId);   // 404 if it's somebody else's
        if (order.paidAt() != null) {
            throw new OrderAlreadyPaidException();
        }
        String email = users.findById(actor.id()).orElseThrow().email();
        String reference = "mp-" + orderId + "-" + UUID.randomUUID();
        int amountKobo = order.totalNaira() * 100;
        payments.create(orderId, reference, amountKobo);   // first our own note, then the call
        return new CheckoutStarted(reference, provider.startCheckout(email, amountKobo, reference));
    }
}
