package com.mamaput.notifications.messages;

import com.mamaput.notifications.events.Event;
import com.mamaput.notifications.events.EventReader;
import com.mamaput.notifications.events.OrderNews;
import com.mamaput.notifications.events.OrderPaid;
import java.time.Duration;
import org.springframework.stereotype.Component;

/** What we do when we hear something about an order. */
@Component
public class OrderMessages {

    private final EventReader reader;
    private final Customers customers;
    private final Sender sender;
    private final Reviews reviews;

    public OrderMessages(EventReader reader, Customers customers, Sender sender, Reviews reviews) {
        this.reader = reader;
        this.customers = customers;
        this.sender = sender;
        this.reviews = reviews;
    }

    /** An exception means: not done, give it to me again later. An event that we don't know is simply done. */
    public void hear(Event event) {
        if (event.is("order.paid", 1)) {
            sendReceipt(event, reader.dataOf(event, OrderPaid.class));
        } else if (event.is("order.ready", 1)) {
            reviews.dontAsk(reader.dataOf(event, OrderNews.class).orderId());
        } else if (event.is("order.collected", 1)) {
            OrderNews order = reader.dataOf(event, OrderNews.class);
            if (order.customerId() != null) {
                reviews.askLater(order.orderId(), event.id(), order.customerId(), Duration.ofHours(1));
            }
        }
    }

    private void sendReceipt(Event event, OrderPaid order) {
        if (order.customerId() == null) {
            return;   // an old order, from before there were accounts
        }
        customers.find(order.customerId()).ifPresent(contact -> sender.sendOnce(event.id(), "receipt",
                order.customerId(), contact.email(), "Your receipt for order " + order.orderId(),
                "Thank you, " + contact.name() + "! We got ₦" + "%,d".formatted(order.totalNaira()) + "."));
    }
}
