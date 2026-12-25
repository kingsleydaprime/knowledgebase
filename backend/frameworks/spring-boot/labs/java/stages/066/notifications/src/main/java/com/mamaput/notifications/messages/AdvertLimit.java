package com.mamaput.notifications.messages;

import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

/** One advert a day, and three in seven days. More than that, and people block our number. */
@Component
public class AdvertLimit {

    private final JdbcTemplate jdbc;

    public AdvertLimit(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** Only inside a transaction: until it ends, nobody else counts for this customer. */
    public boolean reached(long customerId, Instant now) {
        jdbc.query("SELECT pg_advisory_xact_lock(?)", rs -> { }, customerId);
        Instant midnight = now.atZone(QuietHours.LAGOS).toLocalDate().atStartOfDay(QuietHours.LAGOS).toInstant();
        return jdbc.queryForObject("""
                SELECT count(*) FILTER (WHERE sent_at >= ?) >= 1 OR count(*) >= 3
                FROM deliveries JOIN messages ON messages.id = message_id
                WHERE customer_id = ? AND kind = ANY (?) AND sent_at > ?""", Boolean.class,
                Timestamp.from(midnight), customerId, Kind.namesOf(Kind.Manner.ADVERT), Timestamp.from(now.minus(Duration.ofDays(7))));
    }
}
