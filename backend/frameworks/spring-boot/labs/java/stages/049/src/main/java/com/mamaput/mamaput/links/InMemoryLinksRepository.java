package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SortedMap;
import java.util.function.UnaryOperator;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryLinksRepository implements LinksRepository {

    private final Map<String, Link> links = new LinkedHashMap<>();
    private long nextNumber = 238328;

    @Override
    public synchronized Link create(String url, long createdBy, OffsetDateTime expiresAt) {
        Link link = new Link(Base62.of(nextNumber++), url, OffsetDateTime.now(), expiresAt, null, 0);
        links.put(link.code(), link);
        return link;
    }

    @Override
    public synchronized Optional<Link> find(String code) {
        return Optional.ofNullable(links.get(code));
    }

    @Override
    public void addClicks(SortedMap<String, Long> clicks) {
        clicks.forEach((code, number) -> change(code, link -> new Link(link.code(), link.url(), link.createdAt(),
                link.expiresAt(), link.disabledAt(), link.clicks() + number)));
    }

    @Override
    public Optional<Link> disable(String code) {
        return change(code, link -> link.disabledAt() != null ? link : new Link(link.code(), link.url(),
                link.createdAt(), link.expiresAt(), OffsetDateTime.now(), link.clicks()));
    }

    private synchronized Optional<Link> change(String code, UnaryOperator<Link> how) {
        return Optional.ofNullable(links.computeIfPresent(code, (same, link) -> how.apply(link)));
    }

    @Override
    public synchronized List<Link> newest(int limit) {
        return new ArrayList<>(links.values()).reversed().stream().limit(limit).toList();
    }
}
