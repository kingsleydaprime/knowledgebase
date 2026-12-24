package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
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
    public Optional<Link> click(String code) {
        return change(code, link -> new Link(link.code(), link.url(), link.createdAt(),
                link.expiresAt(), link.disabledAt(), link.clicks() + 1));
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
