package com.mamaput.mamaput.webhooks;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryWebhookDeliveries implements WebhookDeliveries {

    private static class Row {
        UUID id;
        String url;
        String body;
        int attempts;
        Instant nextAttemptAt;   // null: no more tries
    }

    private final List<Row> rows = new ArrayList<>();
    private final Clock clock;

    public InMemoryWebhookDeliveries(Clock clock) {
        this.clock = clock;
    }

    @Override
    public synchronized void add(UUID id, String url, String body) {
        Row row = new Row();
        row.id = id;
        row.url = url;
        row.body = body;
        row.nextAttemptAt = clock.instant();
        rows.add(row);
    }

    @Override
    public synchronized Optional<Delivery> claimNext() {
        for (Row row : rows) {
            if (row.nextAttemptAt != null && !row.nextAttemptAt.isAfter(clock.instant())) {
                row.attempts++;
                row.nextAttemptAt = clock.instant().plus(LEASE);
                return Optional.of(new Delivery(row.id, row.url, row.body, row.attempts));
            }
        }
        return Optional.empty();
    }

    @Override
    public void delivered(UUID id) {
        setNext(id, null);
    }

    @Override
    public void failed(UUID id, String error, Duration wait) {
        setNext(id, wait);
    }

    private synchronized void setNext(UUID id, Duration wait) {
        for (Row row : rows) {
            if (row.id.equals(id)) {
                row.nextAttemptAt = wait == null ? null : clock.instant().plus(wait);
            }
        }
    }
}
