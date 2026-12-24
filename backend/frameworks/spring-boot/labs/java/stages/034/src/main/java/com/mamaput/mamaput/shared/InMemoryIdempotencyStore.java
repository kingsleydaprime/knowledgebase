package com.mamaput.mamaput.shared;

import java.time.Instant;
import java.util.HashMap;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryIdempotencyStore implements IdempotencyStore {

    private record Id(long userId, String key) {
    }

    /** answer is null while the work is still going on. */
    private record Row(String fingerprint, Instant claimedAt, Finished answer) {
    }

    private final Map<Id, Row> rows = new HashMap<>();

    @Override
    public synchronized Claim claim(long userId, String key, String fingerprint) {
        Id id = new Id(userId, key);
        Row row = rows.get(id);
        if (row != null && !row.fingerprint().equals(fingerprint)) {
            return new OtherRequest();
        }
        if (row != null && row.answer() != null) {
            return row.answer();
        }
        if (row != null && row.claimedAt().isAfter(Instant.now().minusSeconds(GIVE_UP_AFTER_SECONDS))) {
            return new StillWorking();
        }
        rows.put(id, new Row(fingerprint, Instant.now(), null));
        return new Yours();
    }

    @Override
    public synchronized void finish(long userId, String key, Finished answer) {
        rows.computeIfPresent(new Id(userId, key),
                (id, row) -> new Row(row.fingerprint(), row.claimedAt(), answer));
    }

    @Override
    public synchronized void release(long userId, String key) {
        rows.remove(new Id(userId, key));
    }
}
