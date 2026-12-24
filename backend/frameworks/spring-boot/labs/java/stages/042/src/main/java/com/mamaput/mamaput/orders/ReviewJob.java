package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Mailer;
import org.springframework.stereotype.Component;

@Component
public class ReviewJob implements JobHandler {

    private final OrdersRepository orders;
    private final UsersRepository users;
    private final Mailer mailer;

    public ReviewJob(OrdersRepository orders, UsersRepository users, Mailer mailer) {
        this.orders = orders;
        this.users = users;
        this.mailer = mailer;
    }

    @Override
    public JobKind kind() {
        return JobKind.ASK_FOR_REVIEW;
    }

    @Override
    public void run(String orderId) {
        Order order = orders.findById(Long.parseLong(orderId)).orElseThrow();
        if (order.customerId() == null || !order.status().equals("collected")) {
            return;   // an hour is long: maybe the cook tapped the wrong order, and changed it back
        }
        User customer = users.findById(order.customerId()).orElseThrow();
        mailer.send(customer.email(), "How was your food?",
                "Hello " + customer.name() + ", tell Mama how order " + order.id() + " was.");
    }
}
