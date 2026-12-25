package com.mamaput.mamaput.events;

import com.mamaput.mamaput.events.PgOutbox.Waiting;
import com.mamaput.mamaput.shared.SafeRedis;
import com.mamaput.mamaput.shared.Transactions;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.connection.RedisStreamCommands.XAddOptions;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Carries events from the outbox to the stream, in the order in which we said them. */
@Component
@Profile("worker")
public class Relay {

    public static final String STREAM = "orders";

    private static final Logger LOG = LoggerFactory.getLogger(Relay.class);
    private static final int AT_ONCE = 100;
    private static final XAddOptions KEEP = XAddOptions.maxlen(100_000).approximateTrimming(true);

    private final PgOutbox outbox;
    private final SafeRedis redis;
    private final Transactions transactions;

    public Relay(PgOutbox outbox, SafeRedis redis, Transactions transactions) {
        this.outbox = outbox;
        this.redis = redis;
        this.transactions = transactions;
    }

    @Scheduled(fixedDelayString = "${mama.put.relay-pause}")
    public void passOn() {
        try {
            while (passOnSome() == AT_ONCE) { }   // many are waiting, so no pause now
        } catch (DataAccessException ex) {
            LOG.warn("events are waiting: {}. We try again soon.", ex.getClass().getSimpleName());
        }
    }

    /** If anything breaks in here, the events stay in the outbox. Some may then go out twice, with the same id. */
    int passOnSome() {
        return transactions.inTransaction(() -> {
            if (!outbox.itsMyTurn()) {
                return 0;   // another worker is at it
            }
            List<Waiting> events = outbox.waiting(AT_ONCE);
            for (Waiting waiting : events) {
                redis.commands().opsForStream().add(STREAM, Map.of("event", waiting.event()), KEEP);
            }
            outbox.passedOn(events);
            return events.size();
        });
    }
}
