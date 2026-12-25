package com.mamaput.notifications.messages;

import java.time.Duration;
import java.util.List;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** "How was your food?", an hour after the customer took it. */
@Component
public class Reviews {

    record Due(long orderId, UUID eventId, long customerId) { }

    private static final Logger LOG = LoggerFactory.getLogger(Reviews.class);

    private final JdbcTemplate jdbc;
    private final Customers customers;
    private final Sender sender;

    public Reviews(JdbcTemplate jdbc, Customers customers, Sender sender) {
        this.jdbc = jdbc;
        this.customers = customers;
        this.sender = sender;
    }

    public void askLater(long orderId, UUID eventId, long customerId, Duration wait) {
        jdbc.update("""
                INSERT INTO reviews (order_id, event_id, customer_id, ask_at)
                VALUES (?, ?, ?, now() + ? * interval '1 second') ON CONFLICT DO NOTHING""",
                orderId, eventId, customerId, wait.toSeconds());
    }

    /** The cook tapped the wrong order, and changed it back. */
    public void dontAsk(long orderId) {
        jdbc.update("DELETE FROM reviews WHERE order_id = ? AND asked_at IS NULL", orderId);
    }

    @Scheduled(fixedDelayString = "${notifications.review-pause}")
    public void askNow() {
        List<Due> due = jdbc.query("""
                SELECT order_id, event_id, customer_id FROM reviews
                WHERE asked_at IS NULL AND ask_at <= now() ORDER BY ask_at LIMIT 100""",
                (rs, rowNum) -> new Due(rs.getLong("order_id"), rs.getObject("event_id", UUID.class),
                        rs.getLong("customer_id")));
        for (Due one : due) {
            try {
                ask(one);
                jdbc.update("UPDATE reviews SET asked_at = now() WHERE order_id = ?", one.orderId());
            } catch (RuntimeException ex) {
                LOG.warn("order {}: we ask again in five minutes, {}", one.orderId(), ex.toString());
                jdbc.update("UPDATE reviews SET ask_at = now() + interval '5 minutes' WHERE order_id = ?", one.orderId());
            }
        }
    }

    private void ask(Due one) {
        customers.find(one.customerId()).ifPresent(contact -> sender.sendOnce(one.eventId(), "review",
                one.customerId(), contact.email(), "How was your food?",
                "Hello " + contact.name() + ", tell Mama how order " + one.orderId() + " was."));
    }
}
