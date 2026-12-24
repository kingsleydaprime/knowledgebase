package com.mamaput.mamaput.links;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.function.Function;
import org.springframework.stereotype.Component;

/** The links that people are opening right now, in the memory of this copy of the app. */
@Component
public class LinkCopies {

    static final int MOST = 1000;
    static final Duration KEEP_FOR = Duration.ofSeconds(10);

    /** An empty link means: there's no such code. We remember that, too. */
    private record Copy(Optional<Link> link, Instant until) {
    }

    // true: whatever is used moves to the end, so the first one is the one that nobody has used for longest
    private final Map<String, Copy> copies = new LinkedHashMap<>(16, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<String, Copy> eldest) {
            return size() > MOST;
        }
    };
    private final Clock clock;

    public LinkCopies(Clock clock) {
        this.clock = clock;
    }

    public Optional<Link> get(String code, Function<String, Optional<Link>> load) {
        Instant now = clock.instant();
        synchronized (copies) {
            Copy copy = copies.get(code);
            if (copy != null && now.isBefore(copy.until())) {
                return copy.link();
            }
        }
        Optional<Link> link = load.apply(code);   // not inside the lock: nobody should wait for the database
        synchronized (copies) {
            copies.put(code, new Copy(link, now.plus(KEEP_FOR)));
        }
        return link;
    }

    public void forget(String code) {
        synchronized (copies) {
            copies.remove(code);
        }
    }

    int size() {
        synchronized (copies) {
            return copies.size();
        }
    }
}
