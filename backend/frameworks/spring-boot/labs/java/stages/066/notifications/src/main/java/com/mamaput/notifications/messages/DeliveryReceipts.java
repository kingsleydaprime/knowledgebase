package com.mamaput.notifications.messages;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/** The companies tell us later whether a message arrived. */
@Component
public class DeliveryReceipts {

    private static final Duration STILL_USEFUL = Duration.ofMinutes(30);

    private final JdbcTemplate jdbc;
    private final Clock clock;

    public DeliveryReceipts(JdbcTemplate jdbc, Clock clock) {
        this.jdbc = jdbc;
        this.clock = clock;
    }

    /** False if we don't know this message. The first answer counts, and later ones change nothing. */
    @Transactional
    public boolean hear(Channel channel, String companyId, boolean arrived) {
        List<UUID> first = jdbc.queryForList("""
                UPDATE deliveries SET status = ? WHERE channel = ? AND company_id = ? AND status = 'sent'
                RETURNING message_id""", UUID.class, arrived ? "delivered" : "failed", channel.name(), companyId);
        if (first.isEmpty()) {
            return jdbc.queryForObject("SELECT count(*) FROM deliveries WHERE channel = ? AND company_id = ?",
                    Integer.class, channel.name(), companyId) == 1;
        }
        UUID message = first.getFirst();
        if (arrived) {
            jdbc.update("UPDATE messages SET status = 'delivered' WHERE id = ?", message);
        } else if (jdbc.update("""
                UPDATE messages SET status = 'waiting', why = 'another-channel', send_after = ?
                WHERE id = ? AND kind = ANY (?) AND send_after > ?""", Timestamp.from(clock.instant()), message,
                Kind.namesOf(Kind.Manner.AT_ONCE), Timestamp.from(clock.instant().minus(STILL_USEFUL))) == 0) {
            jdbc.update("UPDATE messages SET status = 'failed', why = 'not-delivered' WHERE id = ?", message);
        }
        return true;
    }
}
