package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Optional;
import java.util.SortedMap;

public interface LinksRepository {

    Link create(String url, long createdBy, OffsetDateTime expiresAt);

    Optional<Link> find(String code);

    /** Adds these numbers, all of them or none. They're sorted, so two copies of the app never block each other. */
    void addClicks(SortedMap<String, Long> clicks);

    /** Switches it off. If it's off already, it keeps the first time. */
    Optional<Link> disable(String code);

    List<Link> newest(int limit);
}
