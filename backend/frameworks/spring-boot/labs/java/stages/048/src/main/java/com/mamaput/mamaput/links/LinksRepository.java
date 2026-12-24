package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Optional;

public interface LinksRepository {

    Link create(String url, long createdBy, OffsetDateTime expiresAt);

    /** Counts a click, and says where the link goes. */
    Optional<Link> click(String code);

    /** Switches it off. If it's off already, it keeps the first time. */
    Optional<Link> disable(String code);

    List<Link> newest(int limit);
}
