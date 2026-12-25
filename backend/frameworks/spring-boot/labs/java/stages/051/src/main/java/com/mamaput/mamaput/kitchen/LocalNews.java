package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.orders.OrderChanged;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

/** Without PostgreSQL the orders are in this one program's memory, so nobody else has screens for them. */
@Component
@Profile("!postgres")
public class LocalNews {

    private final Screens screens;

    public LocalNews(Screens screens) {
        this.screens = screens;
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        screens.orderChanged(change.orderId());
    }
}
