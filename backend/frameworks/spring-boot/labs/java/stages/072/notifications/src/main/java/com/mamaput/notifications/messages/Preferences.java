package com.mamaput.notifications.messages;

import java.util.Arrays;
import java.util.List;
import java.util.Objects;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

/** Which way each customer likes best. */
@Repository
public class Preferences {

    /** channels: the best one first. */
    public record Preference(List<Channel> channels, boolean adverts) { }

    private static final Preference USUAL = new Preference(List.of(Channel.SMS, Channel.EMAIL), false);

    private final JdbcTemplate jdbc;

    public Preferences(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public Preference of(long customerId) {
        return jdbc.query("SELECT channels, adverts FROM preferences WHERE customer_id = ?", (rs, rowNum) ->
                new Preference(Arrays.stream((String[]) rs.getArray("channels").getArray()).map(Channel::valueOf).toList(),
                        rs.getBoolean("adverts")), customerId).stream().findFirst().orElse(USUAL);
    }

    public void save(long customerId, Preference wish) {
        if (wish.channels() == null || wish.channels().stream().anyMatch(Objects::isNull)) {
            throw new IllegalArgumentException("say which channels, or [] for none");
        }
        jdbc.update("""
                INSERT INTO preferences (customer_id, channels, adverts) VALUES (?, ?, ?)
                ON CONFLICT (customer_id) DO UPDATE SET channels = excluded.channels, adverts = excluded.adverts""",
                customerId, wish.channels().stream().map(Channel::name).toArray(String[]::new), wish.adverts());
    }
}
