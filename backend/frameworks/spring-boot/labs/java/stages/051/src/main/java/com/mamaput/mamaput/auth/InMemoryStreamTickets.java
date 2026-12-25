package com.mamaput.mamaput.auth;

import java.time.Clock;
import java.time.Instant;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

@Component
@Profile("!postgres")
public class InMemoryStreamTickets implements StreamTickets {

    private record Ticket(long userId, String path, Instant end) {
    }

    private final Map<String, Ticket> tickets = new ConcurrentHashMap<>();
    private final Clock clock;

    public InMemoryStreamTickets(Clock clock) {
        this.clock = clock;
    }

    @Override
    public String give(long userId, String path) {
        Instant now = clock.instant();
        tickets.values().removeIf(ticket -> !now.isBefore(ticket.end()));   // nobody used these in time
        String ticket = UUID.randomUUID().toString();
        tickets.put(ticket, new Ticket(userId, path, now.plus(GOOD_FOR)));
        return ticket;
    }

    @Override
    public Optional<Long> take(String ticket, String path) {
        return Optional.ofNullable(tickets.remove(ticket))
                .filter(found -> clock.instant().isBefore(found.end()) && found.path().equals(path))
                .map(Ticket::userId);
    }
}
