package com.mamaput.notifications.messages;

import java.util.UUID;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/** Sends a message once for each event, even if the event comes twice. */
@Component
public class Sender {

    private final JdbcTemplate jdbc;
    private final Mailer mailer;

    public Sender(JdbcTemplate jdbc, Mailer mailer) {
        this.jdbc = jdbc;
        this.mailer = mailer;
    }

    /** If the mail doesn't go out, the row disappears, too, and the next try may send it. */
    @Transactional
    public void sendOnce(UUID eventId, String kind, long customerId, String to, String subject, String text) {
        int rows = jdbc.update("""
                INSERT INTO sent_messages (event_id, kind, customer_id) VALUES (?, ?, ?)
                ON CONFLICT DO NOTHING""", eventId, kind, customerId);
        if (rows == 1) {
            mailer.send(to, subject, text);
        }
    }
}
