package com.mamaput.notifications.messages;

import com.mamaput.notifications.Trail;
import java.sql.Timestamp;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import tools.jackson.databind.json.JsonMapper;

/** What we want to tell our customers. Here we only write it down. The Sender does the rest. */
@Repository
public class Messages {

    private final JdbcTemplate jdbc;
    private final JsonMapper json;
    private final Clock clock;

    public Messages(JdbcTemplate jdbc, JsonMapper json, Clock clock) {
        this.jdbc = jdbc;
        this.json = json;
        this.clock = clock;
    }

    /** Once for each customer, kind and thing. Only a message that was stopped may start again. */
    public void tell(long customerId, Kind kind, String about, Map<String, String> blanks, Duration wait) {
        jdbc.update("""
                INSERT INTO messages (customer_id, kind, about, blanks, send_after, request_id) VALUES (?, ?, ?, ?::jsonb, ?, ?)
                ON CONFLICT (customer_id, kind, about) DO UPDATE SET status = 'waiting', send_after = excluded.send_after,
                    request_id = excluded.request_id
                WHERE messages.status = 'stopped'""", customerId, kind.name(), about, json.writeValueAsString(blanks),
                Timestamp.from(clock.instant().plus(wait)), Trail.id());
    }

    /**
     * False if we have heard something newer about this order. The same event again is fine.
     * The row is ours until the transaction ends, so another copy waits with its news about this order.
     */
    public boolean isLatest(long orderId, Instant happenedAt) {
        return jdbc.update("""
                INSERT INTO latest_news (order_id, happened_at) VALUES (?, ?)
                ON CONFLICT (order_id) DO UPDATE SET happened_at = excluded.happened_at
                WHERE latest_news.happened_at <= excluded.happened_at""", orderId, Timestamp.from(happenedAt)) == 1;
    }

    /** It isn't true any more. If it went out already, we can't get it back. */
    public void stop(long customerId, Kind kind, String about) {
        jdbc.update("UPDATE messages SET status = 'stopped' "
                + "WHERE customer_id = ? AND kind = ? AND about = ? AND status = 'waiting'", customerId, kind.name(), about);
    }

    /** One message for each customer who wants adverts. The Sender looks at the limits. */
    public int tellAllWhoWantAdverts(Kind kind, String about, Map<String, String> blanks) {
        return jdbc.update("""
                INSERT INTO messages (customer_id, kind, about, blanks, send_after)
                SELECT customer_id, ?, ?, ?::jsonb, ? FROM preferences WHERE adverts
                ON CONFLICT DO NOTHING""", kind.name(), about, json.writeValueAsString(blanks),
                Timestamp.from(clock.instant()));
    }
}
