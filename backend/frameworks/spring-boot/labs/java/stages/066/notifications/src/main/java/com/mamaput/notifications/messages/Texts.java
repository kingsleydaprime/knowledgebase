package com.mamaput.notifications.messages;

import java.util.Optional;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

/** The words of all messages. Nobody changes a version. You write the next one. */
@Repository
public class Texts {

    private final JdbcTemplate jdbc;

    public Texts(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public Optional<Words> inUse(Kind kind, Channel channel) {
        return jdbc.query("SELECT version, subject, body FROM texts WHERE kind = ? AND channel = ? AND in_use",
                (rs, rowNum) -> new Words(rs.getInt("version"), rs.getString("subject"), rs.getString("body")),
                kind.name(), channel.name()).stream().findFirst();
    }

    /** Saves the next version and returns its number. Nobody gets it yet. */
    public int save(Kind kind, Channel channel, String subject, String body) {
        if (body == null || body.isBlank() || (channel == Channel.EMAIL) != (subject != null)) {
            throw new IllegalArgumentException("a text needs a body, and only an email needs a subject");
        }
        new Words(0, subject, body).fill(kind.example);   // a wrong blank is found now, and not at noon
        return jdbc.queryForObject("""
                INSERT INTO texts (kind, channel, version, subject, body)
                SELECT ?, ?, coalesce(max(version), 0) + 1, ?, ? FROM texts WHERE kind = ? AND channel = ?
                RETURNING version""", Integer.class, kind.name(), channel.name(), subject, body,
                kind.name(), channel.name());
    }

    /** From now on, everybody gets this version. It's also the way back to an old one. */
    @Transactional
    public void use(Kind kind, Channel channel, int version) {
        jdbc.update("UPDATE texts SET in_use = false WHERE kind = ? AND channel = ? AND in_use",
                kind.name(), channel.name());
        if (jdbc.update("UPDATE texts SET in_use = true WHERE kind = ? AND channel = ? AND version = ?",
                kind.name(), channel.name(), version) == 0) {
            throw new IllegalArgumentException("there's no version " + version);   // and the old one stays in use
        }
    }
}
