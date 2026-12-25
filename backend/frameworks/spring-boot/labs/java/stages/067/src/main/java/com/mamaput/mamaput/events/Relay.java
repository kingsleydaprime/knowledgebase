package com.mamaput.mamaput.events;

import com.mamaput.mamaput.events.PgOutbox.Waiting;
import com.mamaput.mamaput.shared.Transactions;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Carries events from the outbox to the bus, in the order in which we said them. */
@Component
@Profile("worker")
public class Relay {

    private static final Logger LOG = LoggerFactory.getLogger(Relay.class);
    private static final int AT_ONCE = 100;

    private final PgOutbox outbox;
    private final Bus bus;
    private final Transactions transactions;

    public Relay(PgOutbox outbox, Bus bus, Transactions transactions) {
        this.outbox = outbox;
        this.bus = bus;
        this.transactions = transactions;
    }

    @Scheduled(fixedDelayString = "${mama.put.relay-pause}")
    public void passOn() {
        try {
            while (passOnSome() == AT_ONCE) { }   // many are waiting, so no pause now
        } catch (RuntimeException ex) {   // each bus has its own exceptions
            LOG.warn("events are waiting: {}. We try again soon.", ex.toString());
        }
    }

    /** If anything breaks in here, the events stay in the outbox. Some may then go out twice, with the same id. */
    int passOnSome() {
        return transactions.inTransaction(() -> {
            if (!outbox.itsMyTurn()) {
                return 0;   // another worker is at it
            }
            List<Waiting> events = outbox.waiting(AT_ONCE);
            if (events.isEmpty()) {
                return 0;
            }
            bus.carry(events.stream().map(Waiting::event).toList());
            outbox.passedOn(events);
            return events.size();
        });
    }
}
