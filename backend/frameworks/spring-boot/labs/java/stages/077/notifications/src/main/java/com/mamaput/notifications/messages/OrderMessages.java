package com.mamaput.notifications.messages;

import com.mamaput.notifications.Trail;
import com.mamaput.notifications.events.Event;
import com.mamaput.notifications.events.EventReader;
import com.mamaput.notifications.events.OrderCancelled;
import com.mamaput.notifications.events.OrderNews;
import com.mamaput.notifications.events.OrderPaid;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/** What we do when we hear something about an order. We only write down what we want to say. */
@Component
public class OrderMessages {

    private static final Logger LOG = LoggerFactory.getLogger(OrderMessages.class);

    private final EventReader reader;
    private final Messages messages;

    public OrderMessages(EventReader reader, Messages messages) {
        this.reader = reader;
        this.messages = messages;
    }

    /** An exception means: not done, give it to me again later. An event that we don't know is simply done. */
    @Transactional
    public void hear(Event event) {
        try (var step = Trail.follow(event.requestId())) {
            LOG.atInfo().addKeyValue("event", event.type()).addKeyValue("eventId", event.id())
                    .addKeyValue("orderId", event.data().path("orderId").asLong()).log("heard {}", event.type());
            try {
                write(event);
            } catch (RuntimeException ex) {
                LOG.warn("couldn't write down what {} means: {}", event.type(), ex.toString());
                throw ex;
            }
        }
    }

    private void write(Event event) {
        if (event.is("order.paid", 1)) {
            OrderPaid order = reader.dataOf(event, OrderPaid.class);
            if (order.customerId() != null) {   // null is an old order, from before there were accounts
                messages.tell(order.customerId(), Kind.RECEIPT, "" + order.orderId(), Map.of("order", "" + order.orderId(),
                        "total", "₦" + "%,d".formatted(order.totalNaira())), Duration.ZERO);
            }
        } else if (event.is("order.ready", 1)) {
            change(event, Kind.REVIEW, Kind.READY, Duration.ZERO);   // maybe the cook tapped the wrong order before
        } else if (event.is("order.collected", 1)) {
            change(event, Kind.READY, Kind.REVIEW, Duration.ofHours(1));
        } else if (event.is("order.cancelled", 1)) {
            cancelled(reader.dataOf(event, OrderCancelled.class));
        }
    }

    private void cancelled(OrderCancelled order) {
        String about = "" + order.orderId();
        String why = order.reason().equals("no-rider") ? "we found no rider" : "you asked us to";
        messages.tell(order.customerId(), Kind.CANCELLED, about, Map.of("order", about, "why", why), Duration.ZERO);
    }

    private void change(Event event, Kind notTrueAnyMore, Kind now, Duration wait) {
        OrderNews order = reader.dataOf(event, OrderNews.class);
        if (order.customerId() != null && messages.isLatest(order.orderId(), event.occurredAt())) {
            String about = "" + order.orderId();
            Map<String, String> blanks = new HashMap<>(Map.of("order", about));
            if (event.data().hasNonNull("dishId")) {   // older events don't say it, and that's fine
                blanks.put("dishId", event.data().get("dishId").asString());
            }
            messages.stop(order.customerId(), notTrueAnyMore, about);
            messages.tell(order.customerId(), now, about, blanks, wait);
        }
    }
}
