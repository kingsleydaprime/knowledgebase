package com.mamaput.mamaput.events;

import com.mamaput.mamaput.shared.Trail;
import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.json.JsonMapper;

@Repository
@Profile("postgres")
public class PgOutbox implements Outbox {

    record Waiting(long number, String event) { }

    private static final long ONE_RELAY = 23;   // any number will do, if nobody else locks it

    private final JdbcTemplate jdbc;
    private final JsonMapper json;
    private final Clock clock;

    public PgOutbox(JdbcTemplate jdbc, JsonMapper json, Clock clock) {
        this.jdbc = jdbc;
        this.json = json;
        this.clock = clock;
    }

    @Override
    @Transactional(propagation = Propagation.MANDATORY)   // without a transaction around it, this is an error
    public void say(EventData data) {
        Event event = new Event(UUID.randomUUID(), data.type(), data.version(), clock.instant(), Trail.id(), data);
        jdbc.update("INSERT INTO outbox (event) VALUES (?)", json.writeValueAsString(event));
    }

    /** True for one relay at a time, until its transaction ends. Two at once would mix up the order. */
    boolean itsMyTurn() {
        return jdbc.queryForObject("SELECT pg_try_advisory_xact_lock(?)", Boolean.class, ONE_RELAY);
    }

    List<Waiting> waiting(int most) {
        return jdbc.query("SELECT number, event FROM outbox WHERE passed_on_at IS NULL ORDER BY number LIMIT ?",
                (rs, rowNum) -> new Waiting(rs.getLong("number"), rs.getString("event")), most);
    }

    void passedOn(List<Waiting> events) {
        jdbc.batchUpdate("UPDATE outbox SET passed_on_at = now() WHERE number = ?",
                events.stream().map(event -> new Object[] {event.number()}).toList());
    }

    @Override
    public int forgetPassedOn(Duration age) {
        return jdbc.update("DELETE FROM outbox WHERE passed_on_at < now() - ? * interval '1 second'", age.toSeconds());
    }
}
